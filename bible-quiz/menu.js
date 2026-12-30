import { quizzes } from './catalog.mjs'
import { t, language, setLanguage } from './languages.js'

const get = (selector) => document.querySelector(selector)
const icon = (path) =>
  `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${path}"/></svg>`
const clock = icon('M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2')
const cards = icon(
  'M3 16V4a1 1 0 0 1 1-1h12M7 8a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1zM11 12h6m-6 4h4',
)
const arrow = icon('M4 12h16m-7-7 7 7-7 7')
function card([id, quiz]) {
  const title = t(...quiz.title)
  const tag = quiz.playable ? 'a' : 'article'
  return `<${tag} class="story" ${quiz.playable ? 'href="./' + id + '/"' : ''}>
    <img class="scene" src="${quiz.image}" alt="" width="1672" height="941" />
    <div class="details">
      <h2>${title}</h2>
      <p>${t(...quiz.description)}</p>
      <div class="facts">
        <span>${cards}${quiz.questions} ${t('kysymystä', 'questions')}</span>
        <span>${clock}${quiz.minutes} min</span>
      </div>
      ${quiz.playable ? `<span class="play primary">${t('Pelaa', 'Play')}${arrow}</span>` : `<span class="soon">${t('Tulossa', 'Coming soon')}</span>`}
    </div>
  </${tag}>`
}
function render() {
  const name = t('Raamattuvisat', 'Bible Quizzes')
  document.title = name + ' · Lightfeet Apps'
  get('h1').textContent = name
  get('.lead').textContent = t(
    'Kootkaa tiimit ja valitkaa visa.',
    'Gather your teams and choose a quiz.',
  )
  get('#guide span').textContent = t('Peliohjeet', 'How to play')
  get('.languages').ariaLabel = t('Kieli', 'Language')
  for (const button of document.querySelectorAll('.lang'))
    button.setAttribute('aria-pressed', String(button.dataset.id === language()))
  get('.cards').innerHTML = Object.entries(quizzes).map(card).join('')
  get('#guide-title').textContent = t('Näin pelaatte', 'How to play')
  get('ol').innerHTML = [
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
    .join('')
  get('dialog button').textContent = t('Sulje', 'Close')
}
get('#guide').onclick = () => get('dialog').showModal()
for (const button of document.querySelectorAll('.lang'))
  button.onclick = () => {
    setLanguage(button.dataset.id)
    render()
  }
function showMenu() {
  setLanguage(localStorage.getItem('tj-language'))
  render()
}
showMenu()
window.addEventListener('pageshow', (event) => {
  if (event.persisted) showMenu()
})
