# Bible Quizzes (Raamattuvisat)

Paths and commands are relative to the repository root unless stated otherwise.

These instructions cover `bible-quiz/`, `_joulupeli/`, the legacy redirects in `joulupeli/` and `christmas-quiz/`, and quiz links and sitemap entries in [scripts/build_site.py](../scripts/build_site.py). See the [quiz README](../_joulupeli/README.md) for local setup, Supabase installation and deployment.

## Where to make changes

- Define public quiz metadata in [catalog.mjs](catalog.mjs). Keep shared gameplay in [game.js](game.js) and interface translations in [languages.js](languages.js).
- Edit menu and game page templates in [build-pages.mjs](../_joulupeli/build-pages.mjs). Run `node _joulupeli/build-pages.mjs` after catalog or template changes. The generator overwrites the HTML files.
- [service.js](service.js) sends player actions to the server. Keep authorization, room isolation, answer locking and scoring on the server in [game-v2.sql](../_joulupeli/game-v2.sql).

## Privacy and compatibility

- Keep question banks and the generated `install-v2.sql` in `_joulupeli/private/`. Never commit them, copy their contents into public files or test fixtures, or serve the entire repository over HTTP. Only public keys belong in the browser.
- Keep the Supabase `joulu` schema private. Verify that the client receives the correct answer, explanation and Scripture reference only at the reveal stage.
- Preserve existing database identifiers, browser session keys and the default quiz ID `christmas`. When changing routing, test both `/joulupeli/` and `/christmas-quiz/` with current `#peli=123456` and legacy `?peli=123456` invitations.

## Scripture and question writing

Focus questions on significant events in the Bible. Aim to give players fresh insights through each question and its explanation by showing why the event matters and how it illuminates the Bible’s central message.

Use the following editions consistently for questions, answers, explanations and verse links.

| Language | Bible edition | Link code | Bible.com version ID |
| --- | --- | --- | --- |
| Finnish (`fi`) | Raamattu Kansalle 2012 | `FINRK` | `1745` |
| English (`en`) | New King James Version | `NKJV` | `114` |

- Write clear, family-friendly questions at varied difficulty levels. Give four distinct choices with exactly one defensible answer in each language.
- Check each question, answer and explanation against the supplied material and the cited passage in both editions. Use each edition’s spelling of personal and place names. Flag anything you cannot verify.
- Use quotation marks only for wording verified verbatim in that edition. Write paraphrases in your own words and identify interpretations explicitly. Avoid questions that require accepting a particular interpretation to score a point.
- Check for differences in meaning and verse numbering. Verify that each displayed reference and its link lead to the intended passage in that edition. If a shared reference would be misleading, flag the mismatch before marking the quiz playable.
- Bilingual cards share one `passage` and one zero-based `correct` index (0–3). Keep equivalent choices in the same order in `fi` and `en`. Switching languages must preserve the room, selected answer, lock status and score.

## Visual design

Follow [style.css](style.css) and [menu.css](menu.css). Use Alegreya for headings, Nunito for body text, dark blue backgrounds, light text and gold accents. Use the [Easter illustration brief](../_joulupeli/kuvitus.md) as a reference for new themes. Check image cropping and readability on phones and the host’s large display.

## Adding a quiz

1. Add a unique ID, languages, artwork, duration, question count, section end numbers and bilingual catalog copy, including `topic` and `searchDescription`. Keep `playable` set to `false` until all listed languages are ready to test.
2. Create `_joulupeli/private/<id>.json` following the checks in [build-install.mjs](../_joulupeli/build-install.mjs). Christmas uses `cards-v2.json`. The bank length, catalog question count and final section end number must agree.
3. Set `playable` to `true` locally and regenerate the quiz pages. Update the playable language paths and modification dates in `build_sitemap` in [scripts/build_site.py](../scripts/build_site.py). Exclude redirects and room invitations. Run `python3 scripts/build_site.py` and review the diff because it also rebuilds other pages.
4. Add a full playthrough test covering both languages and scoring. Run the local checks below.
5. At deployment, install the question bank in Supabase between games and verify the quiz ID and question count before publishing the game link. The installer leaves extra rows behind when a bank is shortened.

## Local checks

Run these commands from `_joulupeli/`. Install dependencies with `npm ci` if needed. Local games and tests require the private banks for all playable quizzes. If any are missing, report which checks could not run.

- Run `npm test` after changes to gameplay, questions or pages.
- Run `npm start` for the local PGlite game. Open `http://127.0.0.1:4318/bible-quiz/` in separate tabs for the host and teams. Check joining, approval, language switching, answer locking, reconnecting and results. A static preview connects to the configured Supabase project.
- Run `npm run test:load` when changing room capacity or concurrent game handling.
- Run `npm run build:install` to prepare a database update. This generates the private SQL file without applying it to Supabase.
