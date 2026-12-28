// Temporary practice server. Only public game assets are served.
import http from 'node:http'
import { networkInterfaces } from 'node:os'
import { randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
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
const joinBase = `http://${lan ? ip : '127.0.0.1'}:${port}/christmas-quiz/`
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
  // Keep the game code and resolve relative scripts and API calls under /christmas-quiz/.
  if (['/', '/christmas-quiz', '/joulupeli', '/joulupeli/', '/joulupeli/index.html'].includes(path)) {
    res.writeHead(307, { Location: '/christmas-quiz/' + search }).end()
    return
  }
  const json = (body) =>
    res.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(body))
  if (path === '/christmas-quiz/practice' && req.method === 'POST') {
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
  if (path === '/christmas-quiz/config.js') {
    res
      .writeHead(200, { 'Content-Type': types.js })
      .end('export default ' + JSON.stringify({ practice: true, joinBase, loopback }))
    return
  }
  const file = path === '/christmas-quiz/' ? 'index.html' : path.slice('/christmas-quiz/'.length)
  const type = types[file.split('.').pop()]
  if (
    type &&
    path.startsWith('/christmas-quiz/') &&
    /^(vendor\/)?[A-Za-z0-9-]+\.[a-z0-9]+$/.test(file)
  ) {
    try {
      const data = await readFile(new URL('../christmas-quiz/' + file, import.meta.url))
      res.writeHead(200, { 'Content-Type': type }).end(data)
      return
    } catch {}
  }
  res.writeHead(404).end()
}
http
  .createServer(handler)
  .listen(port, '127.0.0.1', () => console.log(`Vetäjä http://127.0.0.1:${port}/christmas-quiz/`))
if (lan) http.createServer(handler).listen(port, ip, () => console.log('Tiimit ' + joinBase))
