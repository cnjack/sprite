/**
 * Simple HTTP server with API proxy support
 * For production deployment with PM2
 */

import http from 'http'
import { createServer } from 'vite'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'
import fs from 'fs'

const __dirname = dirname(fileURLToPath(import.meta.url))
const PORT = process.env.PORT || 3000
const API_TARGET = process.env.API_TARGET || 'http://localhost:8000'

// Vite preview server for production
async function createPreviewServer() {
  const previewServer = await createServer({
    configFile: join(__dirname, 'vite.config.ts'),
    preview: {
      port: PORT,
      host: '0.0.0.0',
      proxy: {
        '/v1': {
          target: API_TARGET,
          changeOrigin: true,
          secure: false
        }
      }
    }
  })

  await previewServer.listen()
  console.log(`Production preview server running at http://localhost:${PORT}`)
  console.log(`API proxy configured: /v1 -> ${API_TARGET}`)
}

// Simple HTTP proxy server (fallback)
function createSimpleProxy() {
  const serveStatic = (res, path, contentType) => {
    const filePath = join(__dirname, 'dist', path)
    if (!fs.existsSync(filePath)) {
      res.writeHead(404)
      res.end('Not found')
      return
    }
    const content = fs.readFileSync(filePath)
    res.writeHead(200, { 'Content-Type': contentType })
    res.end(content)
  }

  http.createServer(async (req, res) => {
    const url = new URL(req.url, `http://localhost:${PORT}`)

    // API proxy
    if (url.pathname.startsWith('/v1')) {
      const apiUrl = new URL(url.pathname + url.search, API_TARGET)
      console.log(`Proxying: ${req.method} ${url.pathname} -> ${apiUrl}`)

      try {
        const body = req.method !== 'GET' && req.method !== 'HEAD'
          ? await new Promise((resolve) => {
              let data = ''
              req.on('data', chunk => data += chunk)
              req.on('end', () => resolve(data))
            })
          : undefined

        const fetchOptions = {
          method: req.method,
          headers: Object.fromEntries(Object.entries(req.headers).filter(([k]) => k !== 'host'))
        }
        if (body) fetchOptions.body = body

        const apiRes = await fetch(apiUrl, fetchOptions)

        // Handle binary responses (images, etc.) correctly
        const contentType = apiRes.headers.get('content-type') || ''
        const apiResHeaders = Object.fromEntries(apiRes.headers.entries())
        res.writeHead(apiRes.status, apiResHeaders)

        // Use arrayBuffer for binary data, text for JSON/text
        if (contentType.includes('image/') || contentType.includes('application/octet-stream')) {
          const buffer = Buffer.from(await apiRes.arrayBuffer())
          res.end(buffer)
        } else {
          res.end(await apiRes.text())
        }
      } catch (err) {
        console.error('Proxy error:', err.message)
        res.writeHead(502)
        res.end(JSON.stringify({ error: 'Backend unavailable' }))
      }
      return
    }

    // Static files
    let path = url.pathname === '/' ? '/index.html' : url.pathname
    if (path.endsWith('.js')) serveStatic(res, path, 'application/javascript')
    else if (path.endsWith('.css')) serveStatic(res, path, 'text/css')
    else if (path.endsWith('.svg')) serveStatic(res, path, 'image/svg+xml')
    else if (path.endsWith('.png')) serveStatic(res, path, 'image/png')
    else if (path.endsWith('.jpg') || path.endsWith('.jpeg')) serveStatic(res, path, 'image/jpeg')
    else if (path.endsWith('.woff') || path.endsWith('.woff2')) serveStatic(res, path, 'font/woff')
    else serveStatic(res, path, 'text/html')
  }).listen(PORT, '0.0.0.0', () => {
    console.log(`Simple proxy server running at http://localhost:${PORT}`)
    console.log(`API proxy configured: /v1 -> ${API_TARGET}`)
  })
}

// Use Vite preview if available, otherwise use simple proxy
if (process.env.USE_VITE_PREVIEW === 'true') {
  createPreviewServer().catch(err => {
    console.error('Failed to start Vite preview:', err)
    createSimpleProxy()
  })
} else {
  createSimpleProxy()
}
