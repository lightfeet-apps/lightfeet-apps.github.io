import { readFile, writeFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'
const read = (file) => readFile(new URL(file, import.meta.url), 'utf8')
export async function migration() {
  const cards = JSON.parse(await read('private/cards-v2.json'))
  assert.equal(cards.length, 15)
  for (const card of cards) {
    assert.match(card.passage, /^(LUK|MAT)\.[12]\.\d+(-\d+)?$/)
    assert.ok(Number.isInteger(card.correct) && card.correct >= 0 && card.correct < 4)
    for (const text of [card.fi, card.en]) {
      assert.ok(
        text.title &&
          text.ref &&
          text.why &&
          text.choices.length === 4 &&
          new Set(text.choices).size === 4,
      )
    }
  }
  const bank = JSON.stringify(cards)
  assert.ok(!bank.includes('$cards$'))
  const sql = await read('game-v2.sql')
  return sql.replace(
    '-- PRIVATE_BANK',
    () => `insert into joulu.cards_v2(n,card)
    select ordinality, value from jsonb_array_elements($cards$${bank}$cards$::jsonb) with ordinality
    on conflict(n) do update set card=excluded.card;`,
  )
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  await writeFile(new URL('private/install-v2.sql', import.meta.url), await migration(), {
    mode: 0o600,
  })
