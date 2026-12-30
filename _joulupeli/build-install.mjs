import { quizzes } from '../bible-quiz/catalog.mjs'
import { readFile, writeFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'
const read = (file) => readFile(new URL(file, import.meta.url), 'utf8')
async function seed(id, quiz) {
  assert.match(id, /^[a-z][a-z0-9-]*$/)
  const file = id === 'christmas' ? 'cards-v2.json' : id + '.json'
  const cards = JSON.parse(await read('private/' + file))
  assert.ok(cards.length > 0)
  assert.equal(cards.length, quiz.questions)
  assert.equal(quiz.sections.at(-1)[0], cards.length)
  for (const card of cards) {
    assert.match(card.passage, /^[A-Z0-9]{3}\.[1-9]\d*\.\d+(-\d+)?$/)
    assert.ok(Number.isInteger(card.correct) && card.correct >= 0 && card.correct < 4)
    for (const lang of quiz.languages) {
      const text = card[lang]
      assert.ok(text, 'Missing ' + lang + ' for ' + card.passage)
      for (const ref of text.extra ?? []) {
        assert.match(ref.passage, /^[A-Z0-9]{3}\.[1-9]\d*\.\d+(-\d+)?$/)
        assert.ok(ref.ref)
      }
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
  return `insert into joulu.cards_v2(quiz,n,card)
    select '${id}', ordinality, value from jsonb_array_elements($cards$${bank}$cards$::jsonb) with ordinality
    on conflict(quiz,n) do update set card=excluded.card;`
}
export async function migration() {
  const sql = await read('game-v2.sql')
  const banks = []
  for (const [id, quiz] of Object.entries(quizzes)) {
    if (quiz.playable) banks.push(await seed(id, quiz))
  }
  return sql.replace('-- PRIVATE_BANK', () => banks.join('\n'))
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  await writeFile(new URL('private/install-v2.sql', import.meta.url), await migration(), {
    mode: 0o600,
  })
