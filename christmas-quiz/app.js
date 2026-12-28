import qr from './vendor/qr.mjs'
import * as api from './service.js'

const app = document.querySelector('#app'),
  notice = document.querySelector('#notice'),
  dialog = document.querySelector('#dialog')
const code = new URLSearchParams(location.search).get('peli')?.match(/^\d{6}$/)?.[0] || ''
const letters = 'ABCD'
const total = 15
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
const star = '<img class="star" src="tahti.svg" alt="">'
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
const logo = `<div class="brand">${star} Tähden jäljillä</div>`
const ornament = `<div class="ornament" aria-hidden="true">${star}</div>`
const team = () => state.teams?.find((t) => t.id === state.me)
const active = () => state.teams.filter((t) => t.approved)
const screen = () =>
  document.fullscreenEnabled
    ? btn('screen', icon('screen'), 'quiet square', 'aria-label="Koko näyttö" title="Koko näyttö"')
    : ''
const frame = (body, buttons = '') =>
  `<div class="wrap"><header>${logo}<div class="row">${buttons}${screen()}</div></header>${body}</div>`
function home() {
  const owner = state.host,
    unauthorized = !owner && api.githubUser()
  const access =
    owner || unauthorized
      ? btn('logout', icon('exit') + ' Kirjaudu ulos', 'quiet')
      : api.canHost
        ? btn('host', icon('lock') + ' Pelinvetäjä', 'quiet')
        : ''
  return `<div class="landing">
    <article class="welcome">
    <h1>Tähden jäljillä</h1>${ornament}<p class="subtitle">Koko perheen jouluvisa</p>
    ${
      owner
        ? state.total !== total
          ? `<section class="setup"><h2>Päivitä peli</h2><p>${api.practice ? 'Käynnistä pelipalvelin uudelleen ja päivitä sivu.' : 'Päivitä pelin tietokanta ennen kuin luot uuden pelin.'}</p></section>`
          : `<section class="setup"><h2>Joulukertomus</h2>
    <p>${total} kysymystä · 4 vaihtoehtoa · noin 30 min</p>
    ${btn('create', 'Luo peli ' + icon('arrow'), 'primary wide')}</section>`
        : unauthorized
          ? '<section class="setup"><h2>Ei vetäjän oikeuksia</h2><p>Kirjaudu ulos ja käytä pelin omistajan GitHub-tiliä.</p></section>'
          : `<form id="join">
    <label>Pelikoodi<input name="code" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" required placeholder="000000" autocomplete="off" value="${code}"></label>
    <label>Tiimin nimi<input name="name" maxlength="24" required placeholder="Keksi tiimille nimi" autocomplete="off"></label>
    <button class="primary wide">Liity peliin ${icon('arrow')}</button>
    </form>`
    }
    <nav>${btn('help', icon('help') + ' Peliohjeet', 'quiet')}${access}</nav>
    </article>
    ${api.practice ? '<small class="practice">Harjoituspeli</small>' : ''}
    </div>`
}

function roster() {
  return `<div class="roster">${state.teams
    .map((t) => {
      let status = t.offline
        ? 'Ei yhteyttä'
        : !t.approved
          ? 'Odottaa hyväksyntää'
          : state.stage === 'lobby'
            ? 'Mukana'
            : t.skipped
              ? 'Ohitettu'
              : t.locked
                ? 'Lukittu'
                : 'Miettii'
      const controls = state.host && ['lobby', 'question'].includes(state.stage)
      return `<div class="team ${t.id === state.me ? 'mine' : ''}"><span><strong>${escape(t.name)}</strong>
      <small class="${t.offline ? 'warn' : t.approved && (t.locked || state.stage === 'lobby') ? 'ok' : ''}">${status}</small></span>
      ${
        controls
          ? `<div class="row">${!t.approved ? btn('approve', 'Hyväksy', 'mini', `data-id="${t.id}"`) : ''}
        ${btn('manage', icon('more'), 'quiet square', `data-id="${t.id}" aria-label="Hallitse tiimiä ${escape(t.name)}"`)}</div>`
          : ''
      }</div>`
    })
    .join('')}</div>`
}
function lobby() {
  if (!state.host)
    return frame(`<section class="center panel">${star}<div class="tag">Mukana pelissä</div><h2>${escape(team().name)}</h2>
  <p>Pohtikaa kysymyksiä yhdessä ja lukitkaa tiimin yhteinen vastaus.</p>${roster()}</section>`)
  const url = api.joinBase + '?peli=' + state.code
  const square = qr(0, 'M')
  square.addData(url)
  square.make()
  const count = active().length
  return frame(
    `<div class="lobby">
    <div><div class="tag">Joulukertomus · ${total} kysymystä</div><h1>Tähden jäljillä</h1>
      <div class="ticket">${square.createSvgTag(5, 20, 'Liity peliin')}
        <div><div class="tag">Pelikoodi</div><b>${state.code.slice(0, 3)} ${state.code.slice(3)}</b></div></div>
      ${
        api.practice && api.joinBase.includes('127.0.0.1')
          ? `<p><a href="${escape(url)}" target="_blank" rel="noopener">Avaa tiiminäkymä uudessa välilehdessä ↗</a><br>Puhelimille tarvitaan lähiverkkopeli.</p>`
          : `<p>Skannaa QR-koodi tai syötä pelikoodi osoitteessa<br><strong>${escape(api.joinBase.replace(/^https?:\/\//, ''))}</strong></p>`
      }
    </div>
    <section class="panel"><div class="tag">${icon('people')} Tiimit · ${count} mukana</div>
      ${state.teams.length ? roster() : '<p class="empty">Odotetaan tiimejä…</p>'}
      ${btn('start', 'Aloita peli ' + icon('arrow'), 'wide primary', count ? '' : 'disabled')}
    </section></div>`,
    btn('end', 'Sulje peli', 'quiet'),
  )
}
function reveal() {
  const { card, host, choice, n } = state
  const winners = active().filter((t) => t.won)
  const feedback = host
    ? 'Oikea vastaus'
    : team().skipped
      ? 'Tehtävä ohitettu'
      : choice === card.correct
        ? 'Oikein! +1 piste'
        : 'Oikea vastaus'
  return `<section class="reveal">${star}<div class="tag">${feedback}</div>
    <h2>${letters[card.correct]} · ${escape(card.choices[card.correct])}</h2>
    <p>${escape(card.why)}</p>
    <a target="_blank" rel="noopener noreferrer" href="https://www.bible.com/fi/bible/1745/${encodeURIComponent(card.book)}.FINRK">${escape(card.ref)} · Raamattu Kansalle ↗</a>
    <div class="winners">${winners.length ? winners.map((t) => `<span>${escape(t.name)} <b>+1</b></span>`).join('') : 'Tällä kertaa kukaan ei saanut pistettä.'}</div>
    ${host && card.cue ? btn('cue', 'Juontovinkki', 'quiet') : ''}
    ${host ? btn('next', (n === total ? 'Palkintokoroke' : 'Seuraava tehtävä') + icon('arrow'), 'primary') : '<p class="muted">Odotetaan pelinvetäjää…</p>'}</section>`
}
function question() {
  const { card, host, n } = state
  const title =
    n <= 3
      ? 'Lupaus lapsesta'
      : n <= 5
        ? 'Lapsi syntyy'
        : n <= 9
          ? 'Paimenet kedolla'
          : n === 10
            ? 'Temppelissä'
            : n <= 14
              ? 'Idän tietäjät'
              : 'Matka turvaan'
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
    ${host ? '' : locked || skipped ? `<div role="status" class="tag">${skipped ? 'Tehtävä ohitettu' : icon('lock') + ' Vastaus lukittu'}</div>` : btn('lock', icon('lock') + ' Lukitse vastaus', 'primary wide', choice == null ? 'disabled' : '')}
    </section>
    ${host ? `<aside class="panel"><div class="tag">${icon('lock')} Lukittu ${participants.filter((t) => t.locked).length} / ${participants.length}</div>${roster()}</aside>` : ''}</div>`
  return frame(
    `<div class="task"><div class="progress"><div style="width:${(n * 100) / total}%"></div></div>
    <div class="between"><span>${title}</span> <span>${n} / ${total}</span></div>${body}</div>`,
    host
      ? btn('end', 'Lopeta peli', 'quiet')
      : `<span class="myname">${escape(team().name)} · ${team().score} p</span>`,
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
      `<div class="place rank${g.rank}"><b>${g.rank}.</b><div>${g.names.map(escape).join('<br>')}</div><small>${g.score} / ${total}</small></div>`,
  )
  return frame(`<section class="center final">${star}<div class="tag">Palkintokoroke</div>
  <h2>${groups[0].names.length > 1 ? 'Jaettu voitto!' : 'Onnea voittajille!'}</h2>
  <div class="podium">${results.filter((_, i) => groups[i].rank <= 3).join('')}</div>
  <div class="others">${results.filter((_, i) => groups[i].rank > 3).join('')}</div>
  <p>Hyvää joulua kaikille!</p>
  ${state.host ? btn('end', 'Sulje peli', 'primary') : ''}</section>`)
}
function render() {
  document.body.dataset.stage = state.stage
  document.body.classList.toggle('guest', !state.host)
  const pending = () =>
    frame(
      `<section class="center panel">${star}<div class="tag">Liittymispyyntö lähetetty</div><h2>${escape(state.name)}</h2><p>Odota, että pelinvetäjä hyväksyy tiimisi.</p>${btn('leave', 'Peru pyyntö', 'quiet')}</section>`,
    )
  app.innerHTML = { home, pending, lobby, question, reveal: question, final }[state.stage]()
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
    dialog.close()
    window.scrollTo(0, 0)
  }
  state = next
  render()
  if (next.stage === 'home' && was.stage !== 'home') inform('Peli tai yhteys tiimiin päättyi.')
}

async function sync() {
  if (syncing || running) {
    refreshPending = true
    return
  }
  if (state.stage === 'home') return
  const version = actionVersion
  syncing = true
  try {
    const next = await api.request('state')
    if (version !== actionVersion) return
    update(next)
    if (offline) {
      offline = false
      inform('Yhteys palautui.')
    }
  } catch {
    offline = true
    inform('Yhteys katkesi. Yritetään uudelleen…', true)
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
  dialog.innerHTML = `<h2 id="dialog-title">${title}</h2><p>${body}</p><div class="actions">${actions}${btn('cancel', actions ? 'Peruuta' : 'Sulje', 'quiet')}</div>`
  dialog.showModal()
}
async function run(action, args = {}) {
  if (running) return
  actionVersion++
  running = true
  notice.hidden = true
  try {
    if (action === 'host') {
      if (!(await api.login(true))) return
      action = 'state'
    }
    if (action === 'join' && !(await api.login(false))) return
    const next = await api.request(action, { ...args, n: state.n, room: state.room })
    update(next)
    if (action === 'join' && next.stage === 'home')
      inform('Avoinna olevaa peliä ei löytynyt. Tarkista koodi.')
  } catch (e) {
    inform(e.message)
    refreshPending = true
  } finally {
    running = false
    drain()
  }
}
app.addEventListener('submit', (e) => {
  e.preventDefault()
  const values = Object.fromEntries(new FormData(e.target))
  if (!values.name.trim()) return inform('Anna tiimille nimi.')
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
        inform('Koko näyttö ei ole käytettävissä.')
      }
      return
    case 'logout':
      return api.logout().catch((e) => inform(e.message))
    case 'help':
      return promptBox(
        'Näin pelaatte',
        `Ottakaa yksi puhelin tiimiä kohti. Käyttäkää yhteisen näytön pelikoodia ja keksikää tiimille nimi.<br><br>Pelin ${total} kysymystä seuraavat joulukertomusta enkelin viestistä perheen pakomatkaan.<br><br>Pohtikaa jokaista kysymystä yhdessä. Valitkaa neljästä vaihtoehdosta yksi ja lukitkaa tiimin yhteinen vastaus.<br><br>Oikeasta vastauksesta saa pisteen. Nopeus ei vaikuta. Tasapisteillä sijoitus jaetaan.`,
        '',
      )
    case 'cue':
      return promptBox('Juontovinkki', escape(state.card.cue), '')
    case 'end':
      return promptBox(
        'Suljetaanko peli?',
        'Peli päättyy kaikilta ja tulokset poistuvat.',
        btn('close', 'Sulje peli', 'primary'),
      )
    case 'start':
      if (state.teams.some((t) => !t.approved))
        return promptBox(
          'Aloitetaanko peli?',
          'Hyväksymättömät tiimit jäävät pelin ulkopuolelle.',
          btn('confirm', 'Aloita peli', 'primary'),
        )
      break
    case 'confirm':
      return run('start')
    case 'manage': {
      const t = state.teams.find((t) => t.id === id)
      const skip = state.stage === 'question' && !t.locked && !t.skipped
      return promptBox(
        escape(t.name),
        skip
          ? 'Voit odottaa, ohittaa vain tämän tehtävän tai poistaa tiimin koko pelistä.'
          : 'Poistettu tiimi ei osallistu peliin.',
        (skip ? btn('skip', 'Ohita tämä tehtävä', 'primary', `data-id="${id}"`) : '') +
          btn('remove', 'Poista tiimi', 'danger', `data-id="${id}"`),
      )
    }
    case 'pick':
      choice = +index
      render()
      app.querySelector('[data-index="' + index + '"]').focus({ preventScroll: true })
      return
    case 'lock':
      return run('lock', { choice })
  }
  run(action, { team: id })
})
async function init() {
  try {
    if (await api.connect(sync)) state = await api.request('state')
    render()
  } catch {
    render()
    inform('Peliin ei saatu yhteyttä. Tarkista verkkoyhteys ja lataa sivu uudelleen.', true)
  }
  setInterval(sync, api.practice ? 950 : 5500)
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) sync()
  })
  window.addEventListener('online', sync)
}
init()
