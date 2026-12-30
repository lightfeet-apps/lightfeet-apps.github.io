// Render the public pages without accessing the question bank or a database.
import { mkdir, writeFile } from 'node:fs/promises'
import { quizzes } from '../bible-quiz/catalog.mjs'

const origin = 'https://lightfeetapps.com'
const pathFor = (lang, id = '') => '/bible-quiz/' + (lang === 'en' ? 'en/' : '') + (id ? id + '/' : '')
const languages = ['fi', 'en']
const locales = { fi: 'fi_FI', en: 'en_US' }
const translate = (lang) => (fi, en) => lang === 'fi' ? fi : en
const escape = (text) => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;')

const icon = (path) =>
  `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${path}"/></svg>`
const clock = icon('M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2')
const cards = icon(
  'M3 16V4a1 1 0 0 1 1-1h12M7 8a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1zM11 12h6m-6 4h4',
)
const arrow = icon('M4 12h16m-7-7 7 7-7 7')
function card([id, quiz], t, lang) {
  const playable = quiz.playable && quiz.languages.includes(lang)
  const title = t(...quiz.title)
  const tag = playable ? 'a' : 'article'
  return `<${tag} class="story"${playable ? ' href="./' + id + '/"' : ''}>
    <img class="scene" src="/bible-quiz/${quiz.image}" alt="" width="1672" height="941" />
    <div class="details">
      <h2>${title}</h2>
      <p>${t(...quiz.description)}</p>
      <div class="facts">
        <span>${cards}${quiz.questions} ${t('kysymystä', 'questions')}</span>
        <span>${clock}${quiz.minutes} min</span>
      </div>
      ${playable ? `<span class="play primary">${t('Pelaa', 'Play')}${arrow}</span>` : `<span class="soon">${t('Tulossa', 'Coming soon')}</span>`}
    </div>
  </${tag}>`
}

function menu(lang, name, t) {
  const instructions = [
    t(
      'Valitkaa visa yhteisellä näytöllä. Pelinvetäjä valitsee Luo peli.',
      'Choose a quiz on a shared screen. The host selects Create game.',
    ),
    t(
      'Käyttäkää yhtä puhelinta tiimiä kohti. Skannatkaa QR-koodi tai syöttäkää pelikoodi valitun visan sivulla. Keksikää tiimille nimi.',
      'Use one phone per team. Scan the QR code or enter the game code on the quiz page. Choose a team name.',
    ),
    t(
      'Vetäjä hyväksyy enintään 8 tiimiä ja aloittaa pelin. Jokainen voi vaihtaa oman laitteensa kieltä kesken pelin.',
      'The host approves up to 8 teams and starts the game. Each device can switch languages during play.',
    ),
    t(
      'Pohtikaa yhdessä ja lukitkaa yksi vastaus. Oikeasta vastauksesta saa pisteen. Tasapisteillä sijoitus jaetaan.',
      'Discuss each question and lock in one answer. A correct answer earns one point. Teams with equal scores share their place.',
    ),
  ]
    .map((item) => '<li>' + item + '</li>')
    .join('\n        ')
  return `  <body class="library">
    <div class="tools">
      <button class="quiet" id="guide" aria-haspopup="dialog">
        <svg
          class="icon"
          aria-hidden="true"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
        >
          <circle cx="12" cy="12" r="9.5" />
          <path d="M9 9.5a3 3 0 1 1 4.7 2.45Q12 13 12 14m0 3v.1" />
        </svg>
        <span>${t('Peliohjeet', 'How to play')}</span>
      </button>
      <div class="languages" role="group" aria-label="${t('Kieli', 'Language')}">
        <a class="lang" href="/bible-quiz/" data-id="fi" lang="fi" aria-label="Suomi"${lang === 'fi' ? ' aria-current="page"' : ''}>FI</a>
        <a class="lang" href="/bible-quiz/en/" data-id="en" lang="en" aria-label="English"${lang === 'en' ? ' aria-current="page"' : ''}>EN</a>
      </div>
    </div>
    <main>
      <div class="emblem"><img src="/bible-quiz/book.svg" alt="" width="76" height="62" /></div>
      <h1>${name}</h1>
      <p class="lead">${t('Kootkaa tiimit ja pelatkaa yhdessä suomeksi tai englanniksi.', 'Gather your teams and play together in English or Finnish.')}</p>
      <div class="cards">
${Object.entries(quizzes).map((entry) => card(entry, t, lang)).join('\n')}
      </div>
      <noscript>${t('Peli tarvitsee JavaScriptin.', 'Enable JavaScript to play.')}</noscript>
    </main>
    <footer><img src="/bible-quiz/tahti.svg" alt="" width="17" height="17" />Lightfeet Apps</footer>
    <dialog aria-labelledby="guide-title">
      <h2 id="guide-title">${t('Näin pelaatte', 'How to play')}</h2>
      <ol>
        ${instructions}
      </ol>
      <form method="dialog"><button class="primary wide">${t('Sulje', 'Close')}</button></form>
    </dialog>
  </body>
`
}

function game(quiz, name, t) {
  return `  <body>
    <main id="app">
      <div class="landing">
        <a class="all-games" href="../">← ${t('Kaikki visat', 'All quizzes')}</a>
        <article class="welcome">
          <h1>${name}</h1>
          <p class="subtitle">${t(...quiz.subtitle)}</p>
          <p>${t(...quiz.description)}</p>
          <p class="quiz-facts">${quiz.questions} ${t(...quiz.topic)} · ${quiz.minutes} min</p>
          <noscript>${t('Peli tarvitsee JavaScriptin.', 'Enable JavaScript to play.')}</noscript>
        </article>
      </div>
    </main>
    <div id="notice" role="alert" hidden></div>
    <dialog id="dialog" aria-labelledby="dialog-title"></dialog>
  </body>
`
}

async function build(lang, id = '') {
  const t = translate(lang)
  const quiz = quizzes[id]
  const available = quiz ? quiz.languages : languages
  if (quiz && (!['title', 'subtitle', 'topic', 'story', 'description', 'searchDescription', 'closing']
    .every((field) => t(...quiz[field])) || !quiz.sections.every(([, fi, en]) => t(fi, en))))
    throw Error('Missing public quiz details for ' + id)
  const url = origin + pathFor(lang, id)
  const name = quiz ? t(...quiz.title) : t('Raamattuvisat', 'Bible Quizzes')
  const title = quiz
    ? name + ' · ' + t(...quiz.subtitle)
    : t('Raamattuvisat koko perheelle', 'Family Bible Quizzes') + ' · Lightfeet Apps'
  const description = quiz
    ? t(...quiz.searchDescription)
    : t(
        'Pelaa maksutonta raamattuvisaa perheen tai ystävien kanssa. Tarvitsette yhteisen näytön ja yhden puhelimen tiimiä kohti. Valitse joulu- tai pääsiäisvisa.',
        'Play a free Christmas or Easter Bible quiz with family and friends. Use one shared screen and one phone per team. Play in English or Finnish.',
      )
  const image = origin + '/bible-quiz/' + (quiz || quizzes.christmas).image
  const structured = {
    '@context': 'https://schema.org',
    '@type': quiz ? 'Game' : 'CollectionPage',
    name, description, url, image, inLanguage: lang,
    isAccessibleForFree: true,
    publisher: { '@type': 'Organization', name: 'Lightfeet Apps', url: origin + '/' },
    ...(quiz ? { timeRequired: 'PT' + quiz.minutes + 'M' } : {
      hasPart: Object.entries(quizzes).filter(([, q]) => q.playable && q.languages.includes(lang))
        .map(([slug, q]) => ({ '@type': 'Game', name: t(...q.title), url: origin + pathFor(lang, slug) })),
    }),
  }
  const html = `<!doctype html>
<html lang="${lang}"${quiz ? ' data-quiz="' + id + '"' : ''}>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="${quiz ? '#061531' : '#061330'}" />
    <meta name="referrer" content="no-referrer" />
    <title>${escape(title)}</title>
    <meta name="description" content="${escape(description)}" />
    <link rel="canonical" href="${url}" />
${available.map((code) => `    <link rel="alternate" hreflang="${code}" href="${origin + pathFor(code, id)}" />`).join('\n')}
    <link rel="alternate" hreflang="x-default" href="${origin + pathFor('fi', id)}" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="Lightfeet Apps" />
    <meta property="og:url" content="${url}" />
    <meta property="og:locale" content="${locales[lang]}" />
${available.length > 1 ? `    <meta property="og:locale:alternate" content="${t(locales.en, locales.fi)}" />` : ''}
    <meta property="og:title" content="${escape(title)}" />
    <meta property="og:description" content="${escape(description)}" />
    <meta property="og:image" content="${image}" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="/bible-quiz/${quiz ? quiz.icon : 'book.svg'}" />
    <link rel="stylesheet" href="/bible-quiz/style.css?v=3" />
    ${quiz ? `<link rel="preload" href="/bible-quiz/${quiz.image}" as="image" />` : '<link rel="stylesheet" href="/bible-quiz/menu.css" />'}
    <script type="application/ld+json">
      ${JSON.stringify(structured, null, 2).replaceAll('<', '\\u003c').replaceAll('\n', '\n      ')}
    </script>
    <script type="module" src="/bible-quiz/${quiz ? 'start' : 'menu'}.js?v=3"></script>
  </head>
${quiz ? game(quiz, name, t) : menu(lang, name, t)}</html>
`
  const dir = new URL('..' + pathFor(lang, id), import.meta.url)
  await mkdir(dir, { recursive: true })
  await writeFile(new URL('index.html', dir), html)
}

for (const lang of languages) {
  await build(lang)
  for (const [id, quiz] of Object.entries(quizzes)) if (quiz.playable && quiz.languages.includes(lang)) await build(lang, id)
}
