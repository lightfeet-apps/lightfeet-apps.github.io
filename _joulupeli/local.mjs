import { PGlite } from '@electric-sql/pglite'
import { migration } from './build-install.mjs'

export async function database() {
  const db = new PGlite()
  await db.exec(`
    create role anon;
    create role authenticated;
    create schema auth;
    create function auth.uid() returns uuid language sql as
      'select current_setting(''local.uid'')::uuid';
  `)
  await db.exec(await migration())
  const play = (user, act, args = {}) =>
    db.transaction(async (tx) => {
      await tx.query("select set_config('local.uid',$1,true)", [user])
      await tx.exec('set local role authenticated')
      const result = await tx.query('select public.joulupeli_v2($1,$2) as data', [act, args])
      return result.rows[0].data
    })
  return { db, play }
}
