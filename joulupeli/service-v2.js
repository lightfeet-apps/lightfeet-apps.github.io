import config from './config.js'

export const practice = !!config.practice
export const canHost = !practice || config.loopback
export const joinBase = config.joinBase || new URL('./', location.href).href
let client, channel, notify
const store = sessionStorage
const timeout = () => AbortSignal.timeout(10000)

// A staged Pages release can also serve the previous game until the SQL is installed.
// Active v2 rooms retain access during a rollback.
export async function available() {
  if (practice) return true
  const response = await fetch(config.url + '/rest/v1/rpc/joulupeli_v2_ready', {
    method: 'POST',
    headers: { apikey: config.publishableKey, 'Content-Type': 'application/json' },
    body: '{}',
    signal: timeout(),
  })
  const value = await response.json()
  if (response.status === 404 && value.code === 'PGRST202') return false
  if (!response.ok || typeof value !== 'boolean') throw Error('NETWORK')
  return value || localStorage.getItem('tj-active-v2') === 'yes'
}
async function local(act, args) {
  const res = await fetch('./practice', {
    method: 'POST',
    signal: timeout(),
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token: store.tjV2, act, args }),
  })
  const data = await res.json()
  if (data.expired) {
    store.removeItem('tjV2')
    if (act !== 'state') throw Error('AUTH')
    return { stage: 'home' }
  }
  if (data.error) throw Error(data.error)
  return data
}

export async function connect(onChange) {
  notify = onChange
  if (practice) return !!store.tjV2
  const { default: sdk } = await import('./vendor/supabase.js')
  client = sdk.createClient(config.url, config.publishableKey, {
    auth: { storageKey: 'tahden-jaljilla-v2', detectSessionInUrl: false },
  })
  const { data, error } = await client.auth.getSession()
  if (error) throw error
  return !!data.session
}
async function ensureSession() {
  if (practice) {
    if (!store.tjV2) store.tjV2 = (await local('session', {})).key
    return
  }
  if (!client) throw Error('NETWORK')
  const login = async () => {
    const { data, error } = await client.auth.getSession()
    if (error) throw error
    if (!data.session) {
      const result = await client.auth.signInAnonymously()
      if (result.error) throw Error(result.error.status === 429 ? 'LIMIT' : 'AUTH')
    }
  }
  if (navigator.locks) await navigator.locks.request('tj-v2-signin', login)
  else await login()
}
export async function request(act, args = {}) {
  if (act === 'create' || act === 'join') await ensureSession()
  if (practice) return local(act, args)
  const { data, error } = await client.rpc('joulupeli_v2', { act, args }).abortSignal(timeout())
  if (error)
    throw Error(error.code === 'P0001' ? error.message : error.status === 429 ? 'LIMIT' : 'NETWORK')
  if (data.error) throw Error(data.error)
  if (data.stage === 'home') {
    localStorage.removeItem('tj-active-v2')
    if (channel) {
      client.removeChannel(channel)
      channel = null
    }
  } else if (!channel) {
    localStorage.setItem('tj-active-v2', 'yes')
    const {
      data: { session },
    } = await client.auth.getSession()
    if (!session) throw Error('AUTH')
    const id = session.user.id
    channel = client
      .channel('joulu-v2-' + id)
      .on(
        'postgres_changes',
        {
          event: 'UPDATE',
          schema: 'public',
          table: 'joulu_signal_v2',
          filter: 'recipient=eq.' + id,
        },
        notify,
      )
      .subscribe((status) => {
        if (status === 'SUBSCRIBED') notify()
      })
  }
  return data
}
