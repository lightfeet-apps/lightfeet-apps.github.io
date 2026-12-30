import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { quizzes } from '../bible-quiz/catalog.mjs'
import { database } from './local.mjs'

const owner = randomUUID()
const { db, play } = await database()
after(() => db.close())
const bank = (await db.query("select card from joulu.cards_v2 where quiz='christmas' order by n"))
  .rows
const users = Array.from({ length: 3 }, () => randomUUID())
const admin = (act, args) => play(owner, act, args)
const state = (u) => play(u, 'state')
// Teams can join in the same millisecond, so roster order can differ from user order.
const teamFor = (data, i) => data.teams.find((t) => t.name === 'Tiimi ' + i)
const scores = (data) => users.map((_, i) => teamFor(data, i).score)

test('Supabase safe updates require a WHERE clause for each DELETE and UPDATE', async () => {
  const { rows } = await db.query(
    "select prosrc from pg_proc where oid='public.joulupeli_v2(text,jsonb)'::regprocedure",
  )
  const statements = rows[0].prosrc.match(/^\s*(?:delete from|update)\s+[^;]+;/gim)
  assert.ok(statements?.length)
  for (const sql of statements) assert.match(sql, /\bwhere\b/i)
})

test('only the host can manage a room and no client can read the bank directly', async () => {
  await assert.rejects(
    db.transaction(async (tx) => {
      await tx.exec('set local role authenticated')
      await tx.exec('select * from joulu.cards_v2')
    }),
    /permission denied/,
  )
  const { room, code } = await admin('create')
  await play(users[0], 'join', { code, name: 'pending' })
  for (const op of ['approve', 'remove', 'skip', 'start', 'close', 'next'])
    await assert.rejects(play(users[0], op, { room }), /HOST/)
  await admin('close', { room })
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

const cards = bank.map((row) => ({
  ...row.card.fi,
  correct: row.card.correct,
  book: row.card.passage.slice(0, 5),
}))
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
    assert.equal(turn.card.fi.title, c.title)
    assert.deepEqual(turn.card.fi.choices, c.choices)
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
    assert.deepEqual(Object.keys(waiting.card).sort(), ['en', 'fi'])
    for (const lang of ['fi', 'en'])
      assert.deepEqual(Object.keys(waiting.card[lang]).sort(), ['choices', 'title'])
    await assert.rejects(admin('next', { room, n }), /STALE/)
    await Promise.all([lock(users[1], c.correct), lock(users[2], (c.correct + 2) % 4)])
    const result = await state(owner)
    assert.equal(result.stage, 'reveal')
    assert.equal(result.card.correct, c.correct)
    assert.equal(result.card.fi.ref, c.ref)
    assert.equal(result.card.fi.why, c.why)
    assert.equal(result.card.fi.cue, c.cue)
    assert.equal((await state(users[1])).card.fi.cue, undefined)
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
    await db.query("update joulu.members_v2 set seen=now()-interval '1 minute' where id=$1", [team])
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

test('both translations cover every card and share one answer key', () => {
  for (const { card: c } of bank) {
    for (const lang of ['en', 'fi']) {
      const t = c[lang]
      assert.equal(t.choices.length, 4)
      assert.ok(t.choices[c.correct] && t.why && t.title.endsWith('?'))
      assert.equal(t.ref.split(':')[1].replace('–', '-'), c.passage.slice(6))
    }
    assert.equal(c.fi.ref.replace('Luuk.', 'Luke').replace('Matt.', 'Matthew'), c.en.ref)
    assert.equal(!!c.en.cue, !!c.fi.cue)
  }
})
async function enter(host, user, name = 'Paimenet') {
  const { room, code } = await play(host, 'create')
  const pending = await play(user, 'join', { code, name })
  assert.equal(pending.room, room)
  const team = (await state(host)).teams.find((t) => t.name === name).id
  await play(host, 'approve', { room, team })
  return { room, code, team }
}
test('isolated rooms, foreign commands, stale tabs, exit and expiry', async () => {
  const [a, b, x, y] = Array.from({ length: 4 }, () => randomUUID())
  const one = await enter(a, x),
    two = await enter(b, y)
  assert.notEqual(one.code, two.code)
  assert.equal((await play(a, 'create')).room, one.room)
  assert.equal((await play(x, 'join', { code: two.code, name: 'Swap' })).room, one.room)
  await assert.rejects(play(b, 'close', one), /STALE/)
  await assert.rejects(play(a, 'remove', { room: one.room, team: two.team }), /STALE/)
  await play(a, 'start', one)
  assert.equal((await state(y)).stage, 'lobby')
  await play(x, 'lock', { room: one.room, n: 1, choice: cards[0].correct })
  assert.equal((await state(a)).teams[0].score, 1)
  await play(b, 'start', two)
  assert.equal((await state(y)).teams[0].score, 0)
  await play(a, 'close', one)
  assert.equal((await state(y)).stage, 'question')
  const three = await enter(a, x)
  await assert.rejects(play(a, 'close', one), /STALE/)
  assert.equal((await state(a)).room, three.room)
  await db.query("update joulu.rooms_v2 set expires=now()-interval '1 second' where id=$1", [
    three.room,
  ])
  assert.equal((await state(a)).stage, 'home')
  assert.equal((await state(x)).stage, 'home')
  await play(y, 'leave', two)
  assert.equal((await state(b)).stage, 'empty')
  await play(b, 'close', two)
})
test('rate limit persists across games, new players cannot see a room without approval', async () => {
  const id = randomUUID()
  for (let n = 0; n < 8; n++)
    assert.equal((await play(id, 'join', { code: '000000', name: 'Foo' })).error, 'CODE')
  assert.equal((await play(id, 'join', { code: '000000', name: 'Foo' })).error, 'LIMIT')
  for (let n = 0; n < 4; n++) {
    const { room } = await play(id, 'create')
    await play(id, 'close', { room })
  }
  assert.equal((await play(id, 'create')).error, 'LIMIT')
})

test('Easter plays in Finnish and English and keeps explanations and references private until reveal', async () => {
  const host = randomUUID(), team = randomUUID()
  const bank = JSON.parse(await readFile(new URL('private/easter.json', import.meta.url), 'utf8'))
  const { room, code, total } = await play(host, 'create', { quiz: 'easter' })
  assert.equal(total, 15)
  assert.equal(bank.length, total)
  assert.equal(new Set(bank.map(c => c.fi.title)).size, total)
  assert.equal((await play(team, 'join', { quiz: 'christmas', code, name: 'Testi' })).error, 'CODE')
  const pending = await play(team, 'join', { quiz: 'easter', code, name: 'Testi' })
  assert.equal(pending.stage, 'pending')
  await play(host, 'approve', { room, team: (await state(host)).teams[0].id })
  let turn = await play(host, 'start', { room })
  for (const [i, card] of bank.entries()) {
    const n = i + 1
    assert.equal(turn.stage, 'question')
    assert.equal(turn.n, n)
    assert.equal(turn.quiz, 'easter')
    for (const lang of ['fi', 'en']) {
      const { title, choices, ref, why } = card[lang]
      assert.deepEqual(turn.card[lang], { title, choices })
      assert.match(title, /^[^?]+[?]$/)
      assert.equal(choices.length, 4)
      assert.equal(new Set(choices).size, 4)
      assert.ok(choices[card.correct] && why)
      assert.equal(ref.split(' ').at(-1).replace('–', '-'), card.passage.slice(4).replace('.', ':'))
    }
    assert.deepEqual(card.en.extra?.map(r => r.passage), card.fi.extra?.map(r => r.passage))
    if (n === total) assert.equal(card.en.extra.length, 3)
    assert.equal(turn.card.correct, undefined)
    assert.equal(turn.card.passage, undefined)
    const result = await play(team, 'lock', { room, n, choice: card.correct })
    assert.equal(result.stage, 'reveal')
    assert.deepEqual(result.card.fi, card.fi)
    assert.deepEqual(result.card.en, card.en)
    assert.equal(result.teams[0].score, n)
    turn = await play(host, 'next', { room, n })
  }
  assert.equal(turn.stage, 'final')
  assert.equal(turn.teams[0].score, total)
  await play(host, 'close', { room })
})

test('quiz banks, join codes and round counts stay separate across themes', async () => {
  const [a, b, x, y] = Array.from({ length: 4 }, () => randomUUID())
  assert.equal((await play(b, 'create', { quiz: 'unreleased' })).error, 'PAUSED')
  await db.query(
    "insert into joulu.cards_v2(quiz,n,card) select 'demo',1,card from joulu.cards_v2 where quiz='christmas' and n=2",
  )
  const first = await enter(a, x)
  const other = await play(b, 'create', { quiz: 'demo', total: 999 })
  assert.equal(other.total, 1)
  assert.equal(
    (await play(y, 'join', { code: other.code, name: 'Testi', quiz: 'christmas' })).error,
    'CODE',
  )
  const pending = await play(y, 'join', { code: other.code, name: 'Testi', quiz: 'demo' })
  assert.equal(pending.quiz, 'demo')
  assert.equal(pending.card, undefined)
  const room = other.room
  await play(b, 'approve', { room, team: (await state(b)).teams[0].id })
  await play(a, 'start', first)
  const turn = await play(b, 'start', { room, quiz: 'christmas' })
  assert.equal(turn.card.fi.title, cards[1].title)
  assert.equal((await state(x)).card.fi.title, cards[0].title)
  assert.equal((await state(x)).quiz, 'christmas')
  const result = await play(y, 'lock', { room, n: 1, choice: cards[1].correct })
  assert.equal(result.teams[0].score, 1)
  assert.equal((await play(b, 'next', { room, n: 1 })).stage, 'final')
  assert.equal((await state(a)).stage, 'question')
  await play(a, 'close', first)
  await play(b, 'close', { room })
})

test('20 rooms across themes and 8 team slots per room including pending requests', async () => {
  const clean = await database()
  const send = clean.play
  try {
    await clean.db.query(
      "insert into joulu.cards_v2(quiz,n,card) select 'demo',1,card from joulu.cards_v2 where quiz='christmas' and n=1",
    )
    const hosts = Array.from({ length: 21 }, () => randomUUID())
    const rooms = await Promise.all(
      hosts.map((host, i) => send(host, 'create', { quiz: i % 2 ? 'demo' : 'christmas' })),
    )
    assert.equal(rooms.filter((r) => r.room).length, 20)
    assert.equal(rooms[20].error, 'CAPACITY')
    const { room, code } = rooms[0]
    const teams = Array.from({ length: 9 }, () => randomUUID())
    const joined = await Promise.all(
      teams.map((id, i) => send(id, 'join', { code, name: 'Team ' + i })),
    )
    assert.equal(joined.filter((t) => t.stage === 'pending').length, 8)
    assert.equal(joined[8].error, 'FULL')
    await send(teams[0], 'leave', { room })
    assert.equal((await send(teams[8], 'join', { code, name: 'Team 8' })).stage, 'pending')
    await send(hosts[0], 'close', { room })
    assert.equal((await send(hosts[20], 'create')).stage, 'lobby')
    const totals = (await clean.db.query('select event,amount::int from joulu.usage_v2')).rows
    assert.deepEqual(Object.fromEntries(totals.map((i) => [i.event, i.amount])), {
      created: 21,
      room_limit: 1,
      joined: 9,
      team_limit: 1,
    })
    await assert.rejects(
      clean.db.exec('begin; set local role authenticated; select joulu.daily_v2(); commit'),
      /permission denied/,
    )
    await clean.db.exec('rollback')
    await assert.rejects(
      clean.db.exec('begin; set local role authenticated; select * from joulu.usage_v2; commit'),
      /permission denied/,
    )
    await clean.db.exec('rollback')
  } finally {
    await clean.db.close()
  }
})

test('idle timeout tracks lobby events, never polling or active questions', async () => {
  const h = randomUUID(),
    u = randomUUID()
  const { room, code } = await play(h, 'create')
  const setTime = (minutes) =>
    db.query("update joulu.rooms_v2 set lobby_until=now()+$2*interval '1 minute' where id=$1", [
      room,
      minutes,
    ])
  const minutesLeft = async () =>
    (
      await db.query(
        'select extract(epoch from (lobby_until-now()))/60 as left from joulu.rooms_v2 where id=$1',
        [room],
      )
    ).rows[0].left
  await setTime(1)
  await state(h)
  assert.ok(+(await minutesLeft()) <= 1)
  await play(u, 'join', { code, name: 'New' })
  assert.ok(+(await minutesLeft()) > 29)
  const team = (await state(h)).teams[0].id
  await play(h, 'approve', { room, team })
  await play(h, 'start', { room })
  await setTime(-1)
  assert.equal((await state(h)).stage, 'question')
  await play(h, 'close', { room })
  const idle = await play(h, 'create')
  await db.query("update joulu.rooms_v2 set lobby_until=now()-interval '1 second' where id=$1", [
    idle.room,
  ])
  assert.equal((await state(h)).stage, 'home')
  assert.equal((await play(u, 'join', { code: idle.code, name: 'Test' })).error, 'CODE')
  assert.equal((await play(h, 'create')).stage, 'lobby')
  assert.equal(
    (await db.query('select count(*)::int as n from joulu.rooms_v2 where id=$1', [idle.room]))
      .rows[0].n,
    0,
  )
})

test('daily maintenance respects account type, activity and game membership', async () => {
  const { db, play } = await database()
  try {
    await db.exec(`
      create table auth.users(id uuid primary key, is_anonymous boolean,created_at timestamptz,updated_at timestamptz,last_sign_in_at timestamptz);
      create table auth.sessions(user_id uuid,created_at timestamptz,updated_at timestamptz,refreshed_at timestamp);
      insert into joulu.usage_v2 values (current_date-100,'created',5);
    `)
    const [old, permanent, recent, refreshed, host, updated] = Array.from({ length: 6 }, () =>
      randomUUID(),
    )
    for (const id of [old, permanent, recent, refreshed, host, updated])
      await db.query("insert into auth.users values($1,$2,now()-interval '40 days',null,null)", [
        id,
        id !== permanent,
      ])
    await db.query('update auth.users set last_sign_in_at=now() where id=$1', [recent])
    await db.query('update auth.users set updated_at=now() where id=$1', [updated])
    await db.query("insert into auth.sessions values($1,null,null,now() at time zone 'UTC')", [
      refreshed,
    ])
    const current = await play(host, 'create')
    await db.query('delete from public.joulu_signal_v2 where recipient=$1', [host])
    await db.query("update joulu.attempts_v2 set stamp=now()-interval '5 hours' where uid=$1", [
      host,
    ])
    const dead = await play(randomUUID(), 'create')
    await db.query("update joulu.rooms_v2 set expires=now()-interval '1 hour' where id=$1", [
      dead.room,
    ])
    await db.exec('select joulu.daily_v2();select joulu.daily_v2()')
    const kept = (await db.query('select id from auth.users')).rows.map((r) => r.id)
    assert.deepEqual(kept.sort(), [permanent, recent, refreshed, host, updated].sort())
    assert.deepEqual((await db.query('select id from joulu.rooms_v2')).rows, [{ id: current.room }])
    assert.equal(
      (await db.query("select amount::int from joulu.usage_v2 where event='anonymous_removed'"))
        .rows[0].amount,
      1,
    )
    assert.equal(
      (await db.query('select * from joulu.usage_v2 where day_utc<current_date-90')).rows.length,
      0,
    )
  } finally {
    await db.close()
  }
})

test('the sitemap and static language links cover exactly the playable quizzes and menus', async () => {
  const read = (file) => readFile(new URL('../' + file, import.meta.url), 'utf8')
  const sitemap = await read('sitemap.xml')
  const root = 'https://lightfeetapps.com/bible-quiz/'

  const expected = []
  for (const prefix of ['', 'en/']) {
    const lang = prefix ? 'en' : 'fi'
    const menu = await read('bible-quiz/' + prefix + 'index.html')
    const pages = ['']
    for (const [id, q] of Object.entries(quizzes)) {
      const playable = q.playable && q.languages.includes(lang)
      assert.equal(menu.includes('href="./' + id + '/"'), playable)
      if (playable) pages.push(id + '/')
    }
    for (const page of pages) {
      const url = root + prefix + page
      expected.push(url)
      const html = await read('bible-quiz/' + prefix + page + 'index.html')
      if (page) assert.ok(menu.includes('href="./' + page + '"'))
      assert.ok(html.includes('<html lang="' + lang + '"'))
      assert.ok(html.includes('rel="canonical" href="' + url + '"'))
      assert.ok(html.includes('hreflang="fi" href="' + root + page + '"'))
      assert.equal(html.includes('hreflang="en" href="' + root + 'en/' + page + '"'),
        !page || quizzes[page.slice(0, -1)].languages.includes('en'))
      assert.doesNotMatch(html, /noindex|peli=/)
      const schema = JSON.parse(html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1])
      assert.equal(schema.url, url)
      assert.equal(schema.inLanguage, lang)
      assert.ok(schema.description)
    }
  }
  const locations = Array.from(sitemap.matchAll(/<loc>([^<]+)<\/loc>/g), (match) => match[1])
  assert.deepEqual(locations.filter((url) => url.startsWith(root)).sort(), expected.sort())
})
