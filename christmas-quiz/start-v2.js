try {
  await import('./game.js')
} catch {
  document.getElementById('app').innerHTML =
    '<div class="loading">Tarkista verkkoyhteys. · Check your connection.<br><a href="">Yritä uudelleen · Retry</a></div>'
}
