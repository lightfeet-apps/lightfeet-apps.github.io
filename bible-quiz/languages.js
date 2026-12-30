let lang = localStorage.getItem('tj-language') === 'en' ? 'en' : 'fi'
export const t = (fi, en) => (lang === 'en' ? en : fi)
export const language = () => lang
export function setLanguage(next, remember = true) {
  lang = next === 'en' ? 'en' : 'fi'
  if (remember) localStorage.setItem('tj-language', lang)
  document.documentElement.lang = lang
}
const errors = {
  LIMIT: [
    'Liian monta yritystä. Odota hetki ennen uutta yritystä.',
    'Too many attempts. Please wait before trying again.',
  ],
  CAPTCHA: [
    'Tarkistus ei onnistunut. Tarkista yhteys ja yritä uudelleen.',
    'Verification failed. Check your connection and try again.',
  ],
  CAPACITY: [
    'Kaikki 20 pelihuonetta ovat käytössä. Yritä hetken päästä uudelleen.',
    'All 20 game rooms are in use. Please try again later.',
  ],
  AUTH: [
    'Peli-istuntoa ei voitu avata. Tarkista yhteys ja lataa sivu uudelleen.',
    'Unable to open a game session. Check your connection and reload.',
  ],
  CODE: [
    'Tarkista pelikoodi. Liittyminen voi olla suljettu.',
    'Check the game code. The game may have already started.',
  ],
  NAME: ['Anna tiimille 1–24 merkin nimi.', 'Enter a team name of 1–24 characters.'],
  FULL: [
    'Kaikki 8 tiimipaikkaa ovat varattuja. Tarkista tilanne vetäjältä.',
    'All 8 team slots are taken. Please check with the host.',
  ],
  TAKEN: ['Nimi on jo käytössä. Valitse toinen.', 'That name is taken. Please choose another.'],
  HOST: ['Vain pelinvetäjä voi tehdä tämän.', 'Only the host can do this.'],
  LAST: [
    'Viimeistä tiimiä ei voi poistaa kesken pelin.',
    'You cannot remove the last team during the game.',
  ],
  APPROVE: ['Hyväksy ensin tiimi.', 'Approve a team first.'],
  PICK: ['Valitse vaihtoehto.', 'Choose an answer.'],
  LOCKED: ['Vastausta ei voi enää muuttaa.', 'This answer cannot be changed.'],
  STALE: [
    'Pelitilanne on muuttunut. Tarkista tilanne.',
    'The game has changed. Check the current round.',
  ],
  BUSY: [
    'Palvelu on ruuhkautunut. Yritä myöhemmin uudelleen.',
    'The service is busy. Please try again later.',
  ],
  PAUSED: [
    'Uusia pelejä ei voi luoda juuri nyt. Päivitä sivu.',
    'New games are paused. Please reload.',
  ],
  NETWORK: [
    'Yhteys peliin ei onnistunut. Tarkista yhteys ja lataa sivu uudelleen.',
    'Cannot reach the game. Check your connection and reload.',
  ],
}
export const message = (code) => t(...(Object.hasOwn(errors, code) ? errors[code] : errors.NETWORK))
export const help = (count, bilingual = true) =>
  t(
    'Avaa peli yhteiselle näytölle ja valitse Luo peli. Käyttäkää yhtä puhelinta tiimiä kohti. Skannatkaa QR-koodi tai syöttäkää kuusinumeroinen pelikoodi ja tiimin lempinimi. Vetäjä hyväksyy tiimit. Mukaan mahtuu 8 tiimiä.<br><br>Pohtikaa yhdessä ' +
      count +
      ' kysymystä. Valitkaa neljästä vaihtoehdosta yksi ja lukitkaa vastaus. Oikeasta vastauksesta saa pisteen. Nopeus ei vaikuta. Tasapisteillä sijoitus jaetaan.<br><br>' + (bilingual ? 'Kieltä voi vaihtaa milloin tahansa. ' : '') + 'Palaa peliin samalla selaimella. Aula sulkeutuu 30 minuutin toimettomuuden jälkeen. Peli vanhenee kuuden tunnin kuluttua luomisesta.',
    'Choose Create game on a shared screen. Use one phone per team. Scan the QR code or enter the six-digit game code and a team nickname. The host approves up to 8 teams.<br><br>Discuss all ' +
      count +
      ' questions together. Choose one of four answers and lock it in. Each correct answer earns one point. Take your time. Teams with equal scores share their place.<br><br>Change language at any time. Reopen this page in the same browser to resume. The lobby closes after 30 minutes of inactivity. Games expire six hours after creation.',
  )
