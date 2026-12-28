import { available } from './service-v2.js'
try {
  if (await available()) await import('./game-v2.js')
  else await import('./app.js')
} catch {
  document.getElementById('app').innerHTML =
    '<div class="loading">Tarkista verkkoyhteys. · Check your connection.<br><a href="">Yritä uudelleen · Retry</a></div>'
}
