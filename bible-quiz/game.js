import { quizzes } from './catalog.mjs?v=3'
import qr from './vendor/qr.mjs'
import * as api from './service.js?v=2'
import { t, language, setLanguage, message, help } from './languages.js?v=3'

const app = document.querySelector('#app'),
  notice = document.querySelector('#notice'),
  dialog = document.querySelector('#dialog')
// Keep new room codes in the fragment. Existing ?peli= invitations still work.
const legacy = new URLSearchParams(location.search)
const inviteCode = () => {
  const value = new URLSearchParams(location.hash.slice(1)).get('peli') ?? legacy.get('peli')
  return value?.match(/^\d{6}$/)?.[0] || ''
}
let code = inviteCode()
window.addEventListener('hashchange', () => {
  const field = document.querySelector('#join [name=code]')
  if (field && !running) field.value = code = inviteCode()
})
if (legacy.has('peli')) {
  const robots = document.createElement('meta')
  robots.name = 'robots'
  robots.content = 'noindex'
  document.head.append(robots)
}
const letters = 'ABCD'
const slug = document.documentElement.dataset.quiz
const quiz = quizzes[slug]
if (!quiz?.playable) throw Error('Quiz unavailable')
document.body.style.setProperty(
  '--scene',
  'url("' + new URL(quiz.image, import.meta.url).href + '")',
)
let state = { stage: 'home' },
  choice = null,
  running = false,
  syncing = false,
  refreshPending = false
let noticeTimer,
  offline = false,
  actionVersion = 0
const escape = (s) =>
  String(s ?? '').replace(
    /[<>&"']/g,
    (x) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&#39;' })[x],
  )
const star = `<img class="star" src="/bible-quiz/${quiz.icon}" alt="">`
const icon = (name) =>
  `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${
    {
      arrow: 'M4 12h16m-7-7 7 7-7 7',
      lock: 'M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3',
      people:
        'M3 21v-2a6 5 0 0 1 12 0v2 M12.5 7.5a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0 M16 4a3.5 3.5 0 0 1 0 7 M18 14q4 1 4 6',
      tick: 'M4 13l5 5L20 6',
      help: 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 1 1 4 3q-1 .6-1 2 M12 17v.2',
      screen: 'M3 9V4h5 M16 4h5v5 M3 15v5h5 M16 20h5v-5',
      more: 'M5 12h.2M12 12h.2M19 12h.2',
      exit: 'M10 4H4v16h6 M9 12h12 M16 7l5 5-5 5',
    }[name]
  }"/></svg>`
const btn = (action, text, kind = '', extra = '') =>
  `<button type="button" class="${kind}" data-action="${action}" ${extra}>${text}</button>`
const name = () => t(...quiz.title)
const logo = () => `<div class="brand">${star}<span>${name()}</span></div>`
const ornament = `<div class="ornament" aria-hidden="true">${star}</div>`
const team = () => state.teams?.find((t) => t.id === state.me)
const active = () => state.teams.filter((t) => t.approved)
const screen = () =>
  document.fullscreenEnabled
    ? btn(
        'screen',
        icon('screen'),
        'quiet square',
        `aria-label="${t('Koko näyttö', 'Full screen')}"`,
      )
    : ''
const bilingual = quiz.languages.length > 1
const languages = () => !bilingual ? '' :
  `<div class="languages" role="group" aria-label="${t('Kieli', 'Language')}">${quiz.languages.map((lang) => btn('lang', lang.toUpperCase(), 'lang', `lang="${lang}" aria-label="${lang === 'fi' ? 'Suomi' : 'English'}" data-id="${lang}" aria-pressed="${lang === language()}"`)).join('')}</div>`
const frame = (body, buttons = '') =>
  `<div class="wrap"><header>${logo()}<div class="row controls">${languages()}${buttons}${!state.host && state.stage !== 'pending' ? btn('exit', icon('exit'), 'quiet square exit', `aria-label="${t('Poistu pelistä', 'Leave game')}" title="${t('Poistu pelistä', 'Leave game')}"`) : ''}${screen()}</div></header>${body}</div>`
function home() {
  return `<div class="landing">
    <a class="all-games" href="../">← ${t('Kaikki visat', 'All quizzes')}</a>
    <div class="top">${api.practice ? '<small>' + t('Harjoituspeli', 'Practice game') + '</small>' : ''}${languages()}</div>
    <article class="welcome">
    <h1>${name()}</h1>${ornament}<p class="subtitle">${t(...quiz.subtitle)}</p>
    <p class="quiz-facts">${quiz.questions} ${t(...quiz.topic)} · ${quiz.minutes} min</p>
    <form id="join">
    <label>${t('Pelikoodi', 'Game code')}<input name="code" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" required placeholder="000000" autocomplete="off" value="${code}"></label>
    <label>${t('Tiimin nimi', 'Team name')}<input name="name" maxlength="24" required placeholder="${t('Keksi tiimille nimi', 'Choose a team name')}" autocomplete="off"></label>
    <button class="primary wide">${t('Liity peliin', 'Join game')} ${icon('arrow')}</button>
    ${api.canHost ? btn('create', icon('screen') + t('Luo peli', 'Create game'), 'wide create') : ''}
    </form>
    <nav>${btn('help', icon('help') + t('Peliohjeet', 'How to play'), 'quiet')}</nav>
    </article>
    </div>`
}

function roster() {
  return `<div class="roster">${state.teams
    .map((member) => {
      const status = member.offline
        ? t('Ei yhteyttä', 'Offline')
        : !member.approved
          ? t('Odottaa hyväksyntää', 'Awaiting approval')
          : state.stage === 'lobby'
            ? t('Mukana', 'Ready')
            : member.skipped
              ? t('Ohitettu', 'Skipped')
              : member.locked
                ? t('Lukittu', 'Locked in')
                : t('Miettii', 'Thinking')
      const controls = state.host && ['lobby', 'question'].includes(state.stage)
      return `<div class="team ${member.id === state.me ? 'mine' : ''}"><span><strong>${escape(member.name)}</strong>
      <small class="${member.offline ? 'warn' : member.approved && (member.locked || state.stage === 'lobby') ? 'ok' : ''}">${status}</small></span>
      ${
        controls
          ? `<div class="row">${!member.approved ? btn('approve', t('Hyväksy', 'Approve'), 'mini', `data-id="${member.id}"`) : ''}
        ${btn('manage', icon('more'), 'quiet square', `data-id="${member.id}" aria-label="${t('Hallitse tiimiä', 'Manage team')} ${escape(member.name)}"`)}</div>`
          : ''
      }</div>`
    })
    .join('')}</div>`
}
function lobby() {
  if (!state.host)
    return frame(`<section class="center panel">${star}<div class="tag">${t('Mukana pelissä', 'You’re in')}</div><h2>${escape(team().name)}</h2>
  <p>${t('Pohtikaa kysymyksiä yhdessä ja lukitkaa tiimin yhteinen vastaus.', 'Discuss each question together and lock in one answer for your team.')}</p>${roster()}</section>`)
  const joinBase = api.joinBase(language())
  const url = joinBase + '#peli=' + state.code
  const square = qr(0, 'M')
  square.addData(url)
  square.make()
  const count = active().length
  return frame(
    `<div class="lobby">
    <div><div class="tag">${t(...quiz.story)} · ${state.total} ${t('kysymystä', 'questions')}</div><h1>${name()}</h1>
      <div class="ticket">${square.createSvgTag(5, 20, t('Liity peliin', 'Join game'))}
        <div><div class="tag">${t('Pelikoodi', 'Game code')}</div><b>${state.code.slice(0, 3)} ${state.code.slice(3)}</b></div></div>
      ${
        api.practice && joinBase.includes('127.0.0.1')
          ? `<p><a href="${escape(url)}" target="_blank" rel="noopener">${t('Avaa tiiminäkymä uudessa välilehdessä', 'Open a team in a new tab')} ↗</a><br>${t('Puhelimille tarvitaan lähiverkkopeli.', 'Use LAN mode to play on phones.')}</p>`
          : `<p>${t('Skannaa QR-koodi tai syötä pelikoodi osoitteessa', 'Scan the QR code or enter the game code at')}<br><strong>${escape(joinBase.replace(/^https?:\/\//, ''))}</strong></p>`
      }
    </div>
    <section class="panel"><div class="tag">${icon('people')} ${t('Tiimit · ' + count + ' mukana', 'Teams · ' + count + ' ready')}</div>
      ${state.teams.length ? roster() : '<p class="empty">' + t('Odotetaan tiimejä…', 'Waiting for teams…') + '</p>'}
      ${btn('start', t('Aloita peli', 'Start game') + icon('arrow'), 'wide primary', count ? '' : 'disabled')}
    </section></div>`,
    btn('end', t('Sulje peli', 'Close game'), 'quiet'),
  )
}
function reveal() {
  const { card, host, choice, n } = state
  const text = card[language()]
  const winners = active().filter((t) => t.won)
  const feedback =
    !host && team().skipped
      ? t('Tehtävä ohitettu', 'Question skipped')
      : !host && choice === card.correct
        ? t('Oikein! +1 piste', 'Correct! +1 point')
        : t('Oikea vastaus', 'Correct answer')
  const reference = (passage, label) => {
    const url = t(
      'https://www.bible.com/fi/bible/1745/' + passage + '.FINRK',
      'https://www.bible.com/bible/114/' + passage + '.NKJV',
    )
    return `<a target="_blank" rel="noopener noreferrer" href="${escape(url)}">${escape(label)} ↗</a>`
  }
  return `<section class="reveal">${star}<div class="tag">${feedback}</div>
    <h2>${letters[card.correct]} · ${escape(text.choices[card.correct])}</h2>
    <p>${escape(text.why)}</p>
    ${reference(card.passage, text.ref + ' · ' + t('Raamattu Kansalle', 'NKJV'))}
    ${text.extra ? `<div class="extra-refs">${text.extra.map(({ passage, ref }) => reference(passage, ref)).join('')}</div>` : ''}
    <div class="winners">${winners.length ? winners.map((t) => `<span>${escape(t.name)} <b>+1</b></span>`).join('') : t('Tällä kertaa kukaan ei saanut pistettä.', 'No points this time.')}</div>
    ${host && text.cue ? btn('cue', t('Juontovinkki', 'Host note'), 'quiet') : ''}
    ${host ? btn('next', (n === state.total ? t('Palkintokoroke', 'Podium') : t('Seuraava tehtävä', 'Next question')) + icon('arrow'), 'primary') : '<p class="muted">' + t('Odotetaan pelinvetäjää…', 'Waiting for the host…') + '</p>'}</section>`
}
function question() {
  const { host, n } = state
  const card = state.card[language()]
  const section = quiz.sections.find(([last]) => n <= last)
  const title = section ? t(section[1], section[2]) : t(...quiz.story)
  const split = card.title.lastIndexOf('. ')
  const intro = split < 0 ? '' : card.title.slice(0, split + 1)
  const prompt = split < 0 ? card.title : card.title.slice(split + 2)
  const locked = state.choice != null,
    skipped = team()?.skipped
  const participants = active().filter((t) => !t.skipped)
  let body
  if (state.stage === 'reveal') body = reveal()
  else
    body = `<div class="game ${host ? '' : 'mobile'} quiz"><section>
    ${intro ? `<p class="intro">${escape(intro)}</p>` : ''}
    <h2>${escape(prompt)}</h2>
    <div class="answers">${card.choices
      .map((s, i) => {
        const selected = i === (locked ? state.choice : choice)
        const label = `<b>${letters[i]}</b><span>${escape(s)}</span>${selected ? icon('tick') : ''}`
        return host
          ? `<div class="option">${label}</div>`
          : btn(
              'pick',
              label,
              'option' + (selected ? ' selected' : ''),
              `data-index="${i}" aria-pressed="${selected}" ${locked || skipped ? 'disabled' : ''}`,
            )
      })
      .join('')}</div>
    ${host ? '' : locked || skipped ? `<div role="status" class="tag">${skipped ? t('Tehtävä ohitettu', 'Question skipped') : icon('lock') + t(' Vastaus lukittu', ' Answer locked')}</div>` : btn('lock', icon('lock') + t(' Lukitse vastaus', ' Lock in answer'), 'primary wide', choice == null ? 'disabled' : '')}
    </section>
    ${host ? `<aside class="panel"><div class="tag">${icon('lock')} ${t('Lukittu', 'Locked')} ${participants.filter((t) => t.locked).length} / ${participants.length}</div>${roster()}</aside>` : ''}</div>`
  return frame(
    `<div class="task"><div class="progress"><div style="width:${(n * 100) / state.total}%"></div></div>
    <div class="between"><span>${title}</span> <span>${n} / ${state.total}</span></div>${body}</div>`,
    host
      ? btn('end', t('Lopeta peli', 'End game'), 'quiet')
      : `<span class="myname">${escape(team().name)} · ${team().score} ${t('p', 'pts')}</span>`,
  )
}
function final() {
  const sorted = active().sort((a, b) => b.score - a.score)
  let rank = 0
  const groups = []
  sorted.forEach((t, i) => {
    if (!i || t.score !== sorted[i - 1].score) {
      rank = i + 1
      groups.push({ rank, score: t.score, names: [] })
    }
    groups.at(-1).names.push(t.name)
  })
  const results = groups.map(
    (g) =>
      `<div class="place rank${g.rank}"><b>${g.rank}.</b><div>${g.names.map(escape).join('<br>')}</div><small>${g.score} / ${state.total}</small></div>`,
  )
  return frame(`<section class="center final">${star}<div class="tag">${t('Palkintokoroke', 'Podium')}</div>
  <h2>${groups[0].names.length > 1 ? t('Jaettu voitto!', 'A shared victory!') : t('Onnea voittajille!', 'Congratulations!')}</h2>
  <div class="podium">${results.filter((_, i) => groups[i].rank <= 3).join('')}</div>
  <div class="others">${results.filter((_, i) => groups[i].rank > 3).join('')}</div>
  <p>${t(...quiz.closing)}</p>
  ${state.host ? btn('end', t('Sulje peli', 'Close game'), 'primary') : ''}</section>`)
}
function render() {
  document.title = name() + ' · ' + t(...quiz.subtitle)
  // Reopen the current room in its own theme even if another quiz was selected.
  if (state.quiz && state.quiz !== slug && quizzes[state.quiz]?.playable) {
    const target = quizzes[state.quiz]
    const preferred = localStorage.getItem('tj-language') || language()
    const prefix = preferred === 'en' && target.languages.includes('en') ? 'en/' : ''
    location.replace('/bible-quiz/' + prefix + state.quiz + '/')
    return
  }
  document.body.dataset.stage = state.stage
  document.body.classList.toggle('guest', !state.host)
  const pending = () =>
    frame(
      `<section class="center panel">${star}<div class="tag">${t('Liittymispyyntö lähetetty', 'Request sent')}</div><h2>${escape(state.name)}</h2><p>${t('Odota, että pelinvetäjä hyväksyy tiimisi.', 'Please wait for the host to approve your team.')}</p>${btn('leave', t('Peru pyyntö', 'Cancel request'), 'quiet')}</section>`,
    )
  const empty = () =>
    frame(
      `<section class="center panel">${star}<h2>${t('Kaikki tiimit poistuivat', 'All teams have left')}</h2><p>${t('Sulje peli, niin voit luoda uuden.', 'Close this game to create another one.')}</p>${btn('end', t('Sulje peli', 'Close game'), 'primary')}</section>`,
    )
  app.innerHTML = { home, pending, empty, lobby, question, reveal: question, final }[state.stage]()
}
function inform(msg, persistent = false) {
  clearTimeout(noticeTimer)
  notice.textContent = msg
  notice.hidden = !msg
  if (!persistent) noticeTimer = setTimeout(() => (notice.hidden = true), 5500)
}
function update(next) {
  const was = state
  if (JSON.stringify(was) === JSON.stringify(next)) return
  const transition = next.stage !== was.stage || next.n !== was.n || next.room !== was.room
  if (transition) {
    choice = null
    sessionStorage.removeItem('tj-draft-v2')
    dialog.close()
    window.scrollTo(0, 0)
  }
  state = next
  render()
  if (next.stage === 'home' && was.stage !== 'home')
    inform(t('Peli tai yhteys tiimiin päättyi.', 'You are no longer in this game.'))
}

async function sync() {
  if (syncing || running) {
    refreshPending = true
    return
  }
  if (state.stage === 'home' && !offline) return
  const version = actionVersion
  syncing = true
  try {
    const next = await api.request('state')
    if (version !== actionVersion) return
    update(next)
    if (offline) {
      offline = false
      inform(t('Yhteys palautui.', 'Back online.'))
    }
  } catch {
    offline = true
    inform(t('Yhteys katkesi. Yritetään uudelleen…', 'Connection lost. Reconnecting…'), true)
  } finally {
    syncing = false
    drain()
  }
}
function drain() {
  if (!syncing && !running && refreshPending) {
    refreshPending = false
    queueMicrotask(sync)
  }
}
function promptBox(title, body, actions) {
  dialog.innerHTML = `<h2 id="dialog-title">${title}</h2><p>${body}</p><div class="actions">${actions}${btn('cancel', actions ? t('Peruuta', 'Cancel') : t('Sulje', 'Close'), 'quiet')}</div>`
  dialog.showModal()
}
async function run(action, args = {}) {
  if (running) return
  actionVersion++
  running = true
  notice.hidden = true
  try {
    const next = await api.request(action, { ...args, quiz: slug, n: state.n, room: state.room })
    if (next.stage !== 'home' && (action === 'join' || action === 'create')) {
      code = ''
      if (location.search || location.hash) history.replaceState(null, '', location.pathname)
    }
    update(next)
    if (action === 'join' && next.stage === 'home') inform(message('CODE'))
  } catch (e) {
    if (e.message === 'CANCELLED') return
    inform(message(e.message))
    refreshPending = true
  } finally {
    running = false
    drain()
  }
}
app.addEventListener('submit', (e) => {
  e.preventDefault()
  const values = Object.fromEntries(new FormData(e.target))
  if (!values.name.trim()) return inform(message('NAME'))
  run('join', values)
})
document.addEventListener('click', async (e) => {
  const button = e.target.closest('button[data-action]')
  if (!button || running) return
  const { action, id, index } = button.dataset
  dialog.close()
  switch (action) {
    case 'cancel':
      return
    case 'screen':
      try {
        await (document.fullscreenElement
          ? document.exitFullscreen()
          : document.documentElement.requestFullscreen())
      } catch {
        inform(t('Koko näyttö ei ole käytettävissä.', 'Full screen is unavailable.'))
      }
      return
    case 'lang': {
      const form = document.getElementById('join')
      const values = form ? new FormData(form) : null
      selectLanguage(id)
      render()
      if (values)
        for (const [key, val] of values)
          document.getElementById('join').elements.namedItem(key).value = val
      app.querySelector('[data-id="' + id + '"]')?.focus({ preventScroll: true })
      notice.hidden = true
      return
    }
    case 'help':
      return promptBox(t('Näin pelaatte', 'How to play'), help(quiz.questions, bilingual), '')
    case 'cue':
      return promptBox(t('Juontovinkki', 'Host note'), escape(state.card[language()].cue), '')
    case 'exit':
      return promptBox(
        t('Poistuuko tiimi?', 'Leave this game?'),
        t(
          'Tiimisi poistuu pelistä ja menettää pisteensä. Kesken peliä ei voi liittyä takaisin.',
          'Your team will leave and lose its points. Once play has started you cannot rejoin.',
        ),
        btn('leave', t('Poistu pelistä', 'Leave game'), 'danger'),
      )
    case 'end':
      return promptBox(
        t('Suljetaanko peli?', 'Close this game?'),
        t(
          'Peli päättyy kaikilta ja tulokset poistuvat.',
          'The game ends for everyone and the scores will be cleared.',
        ),
        btn('close', t('Sulje peli', 'Close game'), 'primary'),
      )
    case 'start':
      if (state.teams.some((member) => !member.approved))
        return promptBox(
          t('Aloitetaanko peli?', 'Start game?'),
          t(
            'Hyväksymättömät tiimit jäävät pelin ulkopuolelle.',
            'Teams still waiting for approval will not participate.',
          ),
          btn('confirm', t('Aloita peli', 'Start game'), 'primary'),
        )
      break
    case 'confirm':
      return run('start')
    case 'manage': {
      const member = state.teams.find((m) => m.id === id)
      if (!member) return
      const skip = state.stage === 'question' && !member.locked && !member.skipped
      return promptBox(
        escape(member.name),
        skip
          ? t(
              'Voit odottaa, ohittaa vain tämän tehtävän tai poistaa tiimin koko pelistä.',
              'Wait for the team, skip this question for them or remove them from the game.',
            )
          : t('Poistettu tiimi ei osallistu peliin.', 'Removing a team also clears its points.'),
        (skip
          ? btn('skip', t('Ohita tämä tehtävä', 'Skip this question'), 'primary', `data-id="${id}"`)
          : '') + btn('remove', t('Poista tiimi', 'Remove team'), 'danger', `data-id="${id}"`),
      )
    }
    case 'pick':
      choice = +index
      sessionStorage.setItem(
        'tj-draft-v2',
        JSON.stringify({ room: state.room, n: state.n, choice }),
      )
      render()
      app.querySelector('[data-index="' + index + '"]').focus({ preventScroll: true })
      return
    case 'lock':
      return run('lock', { choice })
  }
  run(action, { team: id })
})
function selectLanguage(lang) {
  if (!quiz.languages.includes(lang)) lang = quiz.languages[0]
  setLanguage(lang, bilingual)
  const alternate = document.querySelector(`link[hreflang="${language()}"]`)
  if (!alternate) return
  const path = new URL(alternate.href).pathname
  if (location.pathname !== path)
    history.replaceState(null, '', path + location.search + location.hash)
  const canonical = document.querySelector('link[rel="canonical"]')
  if (canonical.href === alternate.href) return
  canonical.href = alternate.href
  const description = t(...quiz.searchDescription)
  document.querySelector('meta[name="description"]').content = description
  const og = (key) => document.querySelector(`meta[property="og:${key}"]`)
  og('url').content = canonical.href
  og('title').content = name() + ' · ' + t(...quiz.subtitle)
  og('description').content = description
  og('locale').content = t('fi_FI', 'en_US')
  og('locale:alternate').content = t('en_US', 'fi_FI')
  const schema = document.querySelector('script[type="application/ld+json"]')
  schema.textContent = JSON.stringify({
    ...JSON.parse(schema.textContent), name: name(), url: canonical.href, description, inLanguage: lang,
  })
}
async function init() {
  // A shared invite can use the team's own language even if the host chose another.
  const preference = localStorage.getItem('tj-language')
  const pageLanguage = document.documentElement.lang
  selectLanguage(code && preference ? preference : pageLanguage)
  try {
    if (await api.connect(sync)) state = await api.request('state')
    const draft = JSON.parse(sessionStorage.getItem('tj-draft-v2') || 'null')
    if (
      state.stage === 'question' &&
      state.room === draft?.room &&
      state.n === draft.n &&
      state.choice == null
    )
      choice = draft.choice
    render()
    if (code && state.stage !== 'home')
      inform(
        t(
          'Selain on jo mukana pelissä. Poistu nykyisestä pelistä ennen vaihtoa.',
          'You are already in a game. Leave it before joining another.',
        ),
      )
  } catch {
    offline = true
    render()
    inform(message('NETWORK'), true)
  }
  setInterval(sync, api.practice ? 950 : 5500)
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) sync()
  })
  window.addEventListener('online', sync)
}
init()
