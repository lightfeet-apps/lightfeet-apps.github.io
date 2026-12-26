import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { database, owner } from './local.mjs'

const { db, play } = await database()
after(() => db.close())
const bank = (await db.query('select card from joulu.questions order by n')).rows
const users = Array.from({ length: 3 }, () => randomUUID())
const admin = (act, args) => play(owner, act, args)
const state = (u) => play(u, 'state')
// Teams can join in the same millisecond, so roster order can differ from user order.
const teamFor = (data, i) => data.teams.find((t) => t.name === 'Tiimi ' + i)
const scores = (data) => users.map((_, i) => teamFor(data, i).score)

test('Supabase safe updates require a WHERE clause for each DELETE and UPDATE', async () => {
  const { rows } = await db.query(
    "select prosrc from pg_proc where oid='public.joulupeli(text,jsonb)'::regprocedure",
  )
  const statements = rows[0].prosrc.match(/^\s*(?:delete from|update)\s+[^;]+;/gim)
  assert.ok(statements?.length)
  for (const sql of statements) assert.match(sql, /\bwhere\b/i)
})

test('anonymous sessions cannot select the bank or perform host actions', async () => {
  await assert.rejects(
    db.transaction(async (tx) => {
      await tx.exec('set local role authenticated')
      await tx.exec('select * from joulu.questions')
    }),
    /permission denied/,
  )
  for (const op of ['create', 'approve', 'remove', 'skip', 'start', 'close', 'next'])
    await assert.rejects(play(users[0], op), /Vain pelinvetäjä/)
})

async function setup() {
  const { room, code } = await admin('create')
  assert.match(code, /^\d{6}$/)
  assert.ok((await play(users[0], 'join', { code: '000000', name: 'Testi' })).error)
  for (const [i, user] of users.entries()) {
    const data = await play(user, 'join', { code, name: 'Tiimi ' + i })
    assert.equal(data.stage, 'pending')
    assert.ok(!data.teams && !data.card)
    await assert.rejects(play(user, 'lock', { room, n: 1, choice: 0 }))
    const pending = (await state(owner)).teams.find((t) => !t.approved)
    await admin('approve', { room, team: pending.id })
  }
  const first = await admin('start', { room })
  assert.equal(first.teams.length, 3)
  assert.ok((await play(randomUUID(), 'join', { code, name: 'Myöhässä' })).error)
  return first
}

const cards = bank.map((row) => row.card)
test('15 Christmas questions in the supplied order', () => {
  assert.equal(cards.length, 15)
  assert.equal(new Set(cards.map((c) => c.title)).size, 15)
  assert.equal(cards.filter((c) => c.cue).length, 1)
  assert.ok(cards[9].cue)
  for (const [i, c] of cards.entries()) {
    assert.equal(c.book, i < 2 ? 'LUK.1' : i === 2 ? 'MAT.1' : i < 10 ? 'LUK.2' : 'MAT.2')
    assert.equal(c.title.split('?').length, 2)
    assert.ok(c.title.endsWith('?'))
    assert.equal(c.choices.length, 4)
    assert.equal(new Set(c.choices).size, 4)
    assert.ok(c.choices[c.correct] && c.why && c.ref)
    assert.equal(c.star, undefined)
    assert.ok(!c.music && !c.song)
  }
  assert.equal(new Set(cards.map((c) => c.correct)).size, 4)
})

test('Game plays through with private choices, single scoring and a shared win', async () => {
  let turn = await setup()
  assert.equal(turn.total, 15)
  assert.equal(turn.mode, undefined)
  const { room } = turn
  for (const choice of [-1, 4]) await assert.rejects(play(users[0], 'lock', { room, n: 1, choice }))
  for (const [i, c] of cards.entries()) {
    const n = i + 1
    assert.equal(turn.n, n)
    assert.equal(turn.stage, 'question')
    assert.equal(turn.card.title, c.title)
    assert.deepEqual(turn.card.choices, c.choices)
    assert.equal(turn.card.correct, undefined)
    assert.equal(turn.card.why, undefined)
    assert.equal((await state(users[1])).card.music, undefined)
    const lock = (u, choice) => play(u, 'lock', { room, n, choice })
    await lock(users[0], c.correct)
    await assert.rejects(lock(users[0], (c.correct + 1) % 4))
    assert.equal((await state(users[0])).choice, c.correct)
    const waiting = await state(users[1])
    assert.equal(waiting.choice, null)
    assert.equal(teamFor(waiting, 0).won, null)
    assert.equal(teamFor(waiting, 0).score, i)
    assert.deepEqual(Object.keys(waiting.card).sort(), ['choices', 'title'])
    assert.equal((await admin('next', { room, n })).stage, 'question')
    await Promise.all([lock(users[1], c.correct), lock(users[2], (c.correct + 2) % 4)])
    const result = await state(owner)
    assert.equal(result.stage, 'reveal')
    assert.equal(result.card.correct, c.correct)
    assert.equal(result.card.ref, c.ref)
    assert.equal(result.card.why, c.why)
    assert.equal(result.card.cue, c.cue)
    assert.equal((await state(users[1])).card.cue, undefined)
    assert.deepEqual(scores(result), [n, n, 0])
    await assert.rejects(lock(users[1], c.correct))
    turn = await admin('next', { room, n })
    await assert.rejects(lock(users[0], c.correct))
  }
  assert.equal(turn.stage, 'final')
  assert.deepEqual(scores(turn), [15, 15, 0])
  assert.equal((await admin('close', { room })).total, 15)
  assert.equal((await state(users[0])).stage, 'home')
})

test('offline team can be skipped or removed without blocking reveal', async () => {
  const first = await setup()
  const { room } = first
  const team = teamFor(first, 2).id
  for (const n of [1, 2]) {
    for (const user of users.slice(0, 2)) await play(user, 'lock', { room, n, choice: 1 })
    await db.query("update joulu.teams set seen=now()-interval '1 minute' where id=$1", [team])
    assert.ok(teamFor(await state(owner), 2).offline)
    const result = await admin(n === 1 ? 'skip' : 'remove', { room, n, team })
    assert.equal(result.stage, 'reveal')
    await admin('next', { room, n })
    if (n === 1) {
      const back = await state(users[2])
      assert.equal(back.stage, 'question')
      assert.equal(teamFor(back, 2).skipped, false)
      assert.equal(teamFor(back, 2).score, 0)
    }
  }
  assert.equal((await state(users[2])).stage, 'home')
  await admin('close', { room })
})
