try {
  await import('./game.js?v=3')
} catch {
  document.getElementById('app').innerHTML =
    '<div class="loading">Tarkista verkkoyhteys. · Check your connection.<br><a href="">Yritä uudelleen · Retry</a></div>'
}
