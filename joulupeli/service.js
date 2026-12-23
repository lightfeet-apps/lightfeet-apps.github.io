import config from './config.js'

export const practice = !!config.practice
export const canHost = !practice || config.loopback
export const joinBase = config.joinBase || new URL('./', location.href).href
let client, channel, user, notify
const store = sessionStorage
const timeout = () => AbortSignal.timeout(10000)

async function local(act, args) {
  const res = await fetch('./practice', {
    method: 'POST',
    signal: timeout(),
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token: store.tjToken, act, args }),
  })
  const data = await res.json()
  if (data.expired) {
    store.removeItem('tjToken')
    return { stage: 'home' }
  }
  if (data.error) throw Error(data.error)
  return data
}

async function subscribe() {
  if (!user || practice || channel) return
  channel = client
    .channel('joulu-' + user.id)
    .on(
      'postgres_changes',
      { event: 'UPDATE', schema: 'public', table: 'joulu_signal', filter: 'recipient=eq.' + user.id },
      notify,
    )
    .subscribe((status) => {
      if (status === 'SUBSCRIBED') notify()
    })
}

export async function connect(onChange) {
  notify = onChange
  if (practice) return !!store.tjToken
  if (!config.url || !config.publishableKey) return false
  const { default: sdk } = await import('./vendor/supabase.js')
  client = sdk.createClient(config.url, config.publishableKey, {
    auth: { flowType: 'pkce', storageKey: 'tahden-jaljilla', detectSessionInUrl: true },
  })
  const { data, error } = await client.auth.getSession()
  if (error) throw error
  user = data.session?.user
  if (user) await subscribe()
  return !!user
}

export async function login(host) {
  if (practice) {
    store.tjToken = (await local('session', { host })).key
    return true
  }
  if (!client) throw Error('Peliä ei ole vielä yhdistetty Supabaseen.')
  if (host) {
    const { error } = await client.auth.signInWithOAuth({
      provider: 'github',
      options: { redirectTo: joinBase },
    })
    if (error) throw error
    return false
  }
  if (!user) {
    const { data, error } = await client.auth.signInAnonymously()
    if (error) throw Error('Liittyminen ei onnistunut. Tarkista yhteys ja kokeile uudelleen.')
    user = data.user
    await subscribe()
  }
  return true
}
export async function logout() {
  if (practice) store.removeItem('tjToken')
  else if (client) {
    if (channel) await client.removeChannel(channel)
    const { error } = await client.auth.signOut({ scope: 'local' })
    if (error) throw error
  }
  location.replace(new URL('./', location.href))
}

export async function request(act, args = {}) {
  if (practice) return local(act, args)
  const { data, error } = await client.rpc('joulupeli', { act, args }).abortSignal(timeout())
  if (error) {
    if (error.code === 'P0001') throw Error(error.message)
    throw Error('Yhteys pelipalveluun ei onnistunut. Tarkista yhteys ja pelin asetukset.')
  }
  if (data.error) throw Error(data.error)
  return data
}
export const githubUser = () => user && !user.is_anonymous
