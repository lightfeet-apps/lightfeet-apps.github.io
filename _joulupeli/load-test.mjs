// Reproducible, offline game/load simulation. Do not send synthetic signups to Supabase.
import { database } from './local.mjs'
import { randomUUID } from 'node:crypto'
import { strict as assert } from 'node:assert'
import { performance } from 'node:perf_hooks'

const { db, play } = await database()
const bank = (await db.query("select card from joulu.cards_v2 where quiz='christmas' order by n"))
  .rows
const all = (n, fn) => Promise.all(Array.from({ length: n }, (_, i) => fn(i)))
async function exercise(count) {
  let requests = 0,
    bytes = 0
  const times = []
  const start = performance.now()
  const send = async (uid, act, args = {}) => {
    const row = await play(uid, act, args)
    assert.ok(!row.error)
    requests++
    bytes += Buffer.byteLength(JSON.stringify(row))
    return row
  }
  const games = await all(count, async (game) => {
    const h = randomUUID()
    const { room, code } = await send(h, 'create')
    const teams = await all(3, async (i) => {
      const uid = randomUUID(),
        name = 'Team ' + i
      const pending = await send(uid, 'join', { code, name })
      assert.equal(pending.stage, 'pending')
      assert.equal(pending.card, undefined)
      const team = (await send(h, 'state')).teams.find((t) => t.name === name)
      await send(h, 'approve', { room, team: team.id })
      return { uid, name, score: 0 }
    })
    await send(h, 'start', { room })
    return { h, room, code, teams, game }
  })
  assert.equal(new Set(games.map((g) => g.code)).size, count)
  async function round({ h, room, teams, game }, n) {
    const c = bank[n - 1].card
    const question = await send(h, 'state')
    assert.equal(question.stage, 'question')
    assert.equal(question.n, n)
    assert.equal(question.room, room)
    assert.equal(question.card.correct, undefined)
    const begin = performance.now()
    const states = await Promise.all(
      teams.map(async (team, i) => {
        const right = (game + i + n) % 4 !== 0
        if (right) team.score++
        return send(team.uid, 'lock', { room, n, choice: right ? c.correct : (c.correct + 1) % 4 })
      }),
    )
    assert.equal(states.filter((s) => s.stage === 'reveal').length, 1)
    const reveal = await send(h, 'state')
    times.push(performance.now() - begin)
    assert.equal(reveal.stage, 'reveal')
    assert.equal(reveal.room, room)
    assert.equal(reveal.card.correct, c.correct)
    for (const team of teams)
      assert.equal(reveal.teams.find((t) => t.name === team.name).score, team.score)
    const next = await send(h, 'next', { room, n })
    assert.equal(next.stage, n === 15 ? 'final' : 'question')
  }
  if (count === 5)
    await Promise.all(
      games.map(async (g) => {
        for (let n = 1; n <= 15; n++) {
          if (g.game % 2 === 0) await new Promise((r) => setTimeout(r, 5))
          await round(g, n)
        }
      }),
    )
  else for (let n = 1; n <= 15; n++) await Promise.all(games.map((g) => round(g, n)))
  await Promise.all(
    games.map(async ({ h, room, teams }) => {
      for (const team of teams) {
        const last = await send(team.uid, 'state')
        assert.equal(last.stage, 'final')
        assert.equal(last.room, room)
        assert.equal(last.teams.find((t) => t.name === team.name).score, team.score)
      }
      await send(h, 'close', { room })
    }),
  )
  assert.equal((await db.query('select count(*)::int as n from joulu.members_v2')).rows[0].n, 0)
  times.sort((a, b) => a - b)
  console.log({
    rooms: count,
    sessions: count * 4,
    locks: count * 45,
    requests,
    bytes,
    durationMs: Math.round(performance.now() - start),
    lockBatchToRevealP95Ms: Math.ceil(times[Math.floor(times.length * 0.95)]),
  })
}
try {
  await exercise(5)
  await exercise(10)
} finally {
  await db.close()
}
