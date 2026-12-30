import { t, language } from './languages.js?v=3'

// Load Cloudflare only when a new anonymous session needs verification.
function loadWidget() {
  if (window.turnstile) return Promise.resolve(window.turnstile)
  return new Promise((resolve, reject) => {
    const script = document.createElement('script')
    const fail = () => {
      clearTimeout(timer)
      script.remove()
      reject(Error('CAPTCHA'))
    }
    const timer = setTimeout(fail, 15000)
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit'
    script.onerror = fail
    script.onload = () => {
      clearTimeout(timer)
      if (!window.turnstile) return fail()
      resolve(window.turnstile)
    }
    document.head.append(script)
  })
}

export async function verifyPlayer(sitekey) {
  const box = document.createElement('dialog')
  box.className = 'verification'
  box.setAttribute('aria-labelledby', 'verification-title')
  box.innerHTML = `<h2 id="verification-title">${t('Varmistetaan yhteys', 'Verifying your connection')}</h2>
    <p>${t('Odota hetki. Tee tarvittaessa alla oleva tarkistus.', 'Please wait. Complete the check below if prompted.')}</p>
    <div></div><button type="button" class="quiet wide">${t('Peruuta', 'Cancel')}</button>`
  document.body.append(box)
  let widget, timer, api
  try {
    box.showModal()
    return await new Promise((resolve, reject) => {
      const fail = () => reject(Error('CAPTCHA'))
      const cancel = () => reject(Error('CANCELLED'))
      box.querySelector('button').onclick = cancel
      box.oncancel = cancel
      timer = setTimeout(fail, 120000)
      loadWidget()
        .then((loaded) => {
          if (!box.open) return
          api = loaded
          widget = api.render(box.querySelector('div'), {
            sitekey,
            theme: 'dark',
            language: language(),
            size: 'compact',
            retry: 'never',
            callback: (token) => (token ? resolve(token) : fail()),
            'error-callback': fail,
            'timeout-callback': fail,
            'expired-callback': fail,
          })
        })
        .catch(fail)
    })
  } finally {
    clearTimeout(timer)
    try {
      if (widget != null) api.remove(widget)
    } finally {
      box.close()
      box.remove()
    }
  }
}
