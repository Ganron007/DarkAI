import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import { evaluateAuditRules } from './src/lib/audit-live.js'

const triageDir = path.dirname(fileURLToPath(import.meta.url))
const repoRoot = path.resolve(triageDir, '../..')

// FEAT-01: dev-server-only live audit tail. GET /api/audit-live?tail=N reads
// the repo's artifacts/logs/prompt-audit.jsonl (fixed path — no user-supplied
// file paths) and evaluates tools/detection/audit-rules.json in-process.
function auditLivePlugin() {
  return {
    name: 'darkai-audit-live',
    configureServer(server) {
      server.middlewares.use('/api/audit-live', (req, res) => {
        const send = (code, payload) => {
          res.statusCode = code
          res.setHeader('Content-Type', 'application/json')
          res.end(JSON.stringify(payload))
        }
        try {
          const url = new URL(req.url, 'http://localhost')
          const parsed = parseInt(url.searchParams.get('tail') || '500', 10)
          const tail = Math.min(Math.max(Number.isNaN(parsed) ? 500 : parsed, 1), 5000)
          const auditPath = path.join(repoRoot, 'artifacts/logs/prompt-audit.jsonl')
          const rulesPath = path.join(repoRoot, 'tools/detection/audit-rules.json')
          if (!fs.existsSync(auditPath)) {
            send(404, { error: 'audit log not found', path: 'artifacts/logs/prompt-audit.jsonl' })
            return
          }
          const records = fs
            .readFileSync(auditPath, 'utf8')
            .split('\n')
            .filter(Boolean)
            .slice(-tail)
            .map((l) => {
              try { return JSON.parse(l) } catch { return null }
            })
            .filter(Boolean)
          const rules = JSON.parse(fs.readFileSync(rulesPath, 'utf8')).rules || []
          const alerts = evaluateAuditRules(records, rules).slice(-100)
          send(200, {
            generatedAt: new Date().toISOString(),
            scanned: records.length,
            rulesActive: rules.length,
            alertCount: alerts.length,
            alerts,
          })
        } catch (e) {
          send(500, { error: String(e.message || e) })
        }
      })
    },
  }
}

export default defineConfig({
  // Relative base so the built bundle works from any path (S3 bucket root,
  // CloudFront, or a sub-folder) without rewriting asset URLs.
  base: './',
  plugins: [vue(), tailwindcss(), auditLivePlugin()],
  worker: {
    format: 'es',
  },
  server: {
    port: 5173,
  },
})
