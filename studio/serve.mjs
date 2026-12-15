import { createServer } from "node:http"
import { readFile } from "node:fs/promises"
import { extname } from "node:path"
import { onRequest } from "../functions/api/video.js"

const host = "127.0.0.1:8788"
const types = {
  ".html": "text/html", ".css": "text/css", ".js": "text/javascript",
  ".svg": "image/svg+xml", ".webp": "image/webp", ".ttf": "font/ttf", ".mp4": "video/mp4",
}
createServer(async (req, res) => {
  res.setHeader("Cache-Control", "no-store")
  res.setHeader("Referrer-Policy", "no-referrer")
  try {
    if (req.headers.host !== host) return res.writeHead(403).end()
    const url = new URL(req.url, "http://" + host)
    if (url.pathname === "/api/video") {
      const chunks = []
      let size = 0
      for await (const chunk of req) {
        size += chunk.length
        if (size > 1024) return res.writeHead(413).end()
        chunks.push(chunk)
      }
      const request = new Request(url, {
        method: req.method, headers: req.headers,
        body: size ? Buffer.concat(chunks) : undefined,
      })
      const response = await onRequest({ request })
      res.writeHead(response.status, Object.fromEntries(response.headers))
      return res.end(await response.text())
    }
    const path = url.pathname === "/" ? "/index.html" : url.pathname
    const type = types[extname(path)]
    if (!type || !/^\/(?:studio-assets\/|reels\/)?[\w-]+\.\w+$/.test(path)) return res.writeHead(404).end()
    const file = await readFile(new URL("../website" + path, import.meta.url))
    res.writeHead(200, { "Content-Type": type })
    res.end(file)
  } catch {
    res.writeHead(404).end()
  }
}).listen(8788, "127.0.0.1", () => console.log("http://" + host + "/studio.html"))
