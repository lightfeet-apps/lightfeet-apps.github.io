// Temporary practice server. Only public game assets are served.
import http from 'node:http'
import { networkInterfaces } from 'node:os'
import { randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { quizzes } from '../bible-quiz/catalog.mjs'
import { database } from './local.mjs'
const { play } = await database()
const port = Number(process.env.PORT || 4318)
const lan = process.argv.includes('--lan')
const addresses = Object.values(networkInterfaces())
  .flat()
  .filter(
    (a) =>
      a.family === 'IPv4' &&
      !a.internal &&
      /^(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)/.test(a.address),
  )
  .map((a) => a.address)
const ip = process.env.GAME_IP || addresses[0]
if (lan && !addresses.includes(ip)) throw Error('Tarkista lähiverkon osoite (GAME_IP).')
const base = '/bible-quiz/'
const games = Object.keys(quizzes).filter((key) => quizzes[key].playable)
const englishGames = games.filter((id) => quizzes[id].languages.includes('en'))
const joinBase = `http://${lan ? ip : '127.0.0.1'}:${port}${base}`
const types = {
  html: 'text/html',
  css: 'text/css',
  js: 'text/javascript',
  mjs: 'text/javascript',
  woff2: 'font/woff2',
  webp: 'image/webp',
  svg: 'image/svg+xml',
  txt: 'text/plain',
}
const sessions = new Map()
// Retire old practice sessions and cap memory use.
setInterval(() => {
  for (const [key, session] of sessions) if (session.until < Date.now()) sessions.delete(key)
}, 60000).unref()
const handler = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store')
  res.setHeader('X-Content-Type-Options', 'nosniff')
  res.setHeader('X-Frame-Options', 'DENY')
  const host = req.headers.host
  const loopback = req.socket.localAddress === '127.0.0.1'
  if (host !== `${loopback ? '127.0.0.1' : ip}:${port}`) {
    res.writeHead(403).end()
    return
  }
  const { pathname: path, search } = new URL(req.url, 'http://' + host)
  const redirect = (target) => res.writeHead(307, { Location: target + search }).end()
  if (/^\/(joulupeli|christmas-quiz)(\/(index\.html)?)?$/.test(path))
    return redirect(base + 'christmas/')
  if (path === '/' || path === '/bible-quiz') return redirect(base)
  if (path === base + 'en' || games.some((id) => path === base + id) || englishGames.some((id) => path === base + 'en/' + id))
    return redirect(path + '/')
  if (!path.startsWith(base)) return res.writeHead(404).end()
  const route = path.slice(base.length)
  const json = (body) =>
    res.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(body))
  if (games.some((id) => route === id + '/practice') && req.method === 'POST') {
    if (
      req.headers.origin !== 'http://' + host ||
      req.headers['content-type'] !== 'application/json'
    ) {
      res.writeHead(403).end()
      return
    }
    try {
      let data = ''
      for await (const chunk of req) {
        data += chunk
        if (data.length > 2048) throw Error()
      }
      const { token, act, args } = JSON.parse(data)
      if (act === 'session') {
        const key = randomUUID()
        if (sessions.size >= 500) return json({ error: 'BUSY' })
        sessions.set(key, { user: randomUUID(), until: Date.now() + 86400000 })
        return json({ key })
      }
      if (!sessions.has(token)) return json({ expired: true })
      if (act === 'create' && !loopback) return json({ error: 'HOST' })
      sessions.get(token).until = Date.now() + 86400000
      return json(await play(sessions.get(token).user, act, args))
    } catch (error) {
      return json({ error: error.code === 'P0001' ? error.message : 'NETWORK' })
    }
  }
  if (route === 'config.js') {
    res
      .writeHead(200, { 'Content-Type': types.js })
      .end('export default ' + JSON.stringify({ practice: true, joinBase, loopback }))
    return
  }
  const file = path.endsWith('/') ? route + 'index.html' : route
  const englishPage = file === 'en/index.html' || englishGames.some((id) => file === 'en/' + id + '/index.html')
  const type = types[file.split('.').pop()]
  const parts = file.split('/')
  if (
    type &&
    (englishPage || parts.length === 1 || (parts.length === 2 && ['vendor', ...games].includes(parts[0]))) &&
    /^[A-Za-z0-9-]+\.[a-z0-9]+$/.test(parts.at(-1))
  ) {
    try {
      const data = await readFile(new URL('../bible-quiz/' + file, import.meta.url))
      res.writeHead(200, { 'Content-Type': type }).end(data)
      return
    } catch {}
  }
  res.writeHead(404).end()
}
http
  .createServer(handler)
  .listen(port, '127.0.0.1', () => console.log(`Vetäjä http://127.0.0.1:${port}${base}`))
if (lan) http.createServer(handler).listen(port, ip, () => console.log('Tiimit ' + joinBase))
