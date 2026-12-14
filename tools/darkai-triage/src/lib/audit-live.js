// Live audit-tail evaluation (FEAT-01): mirrors scripts/detect.ps1 semantics
// (pattern / equals / gte over dotted fields) for the Vite dev-server plugin
// in vite.config.js. Pure functions — unit-tested via tests/smoke.mjs.

export function getField(obj, path) {
  let value = obj
  for (const part of String(path).split('.')) {
    if (value == null) return undefined
    if (typeof value === 'string') return value
    value = value[part]
  }
  return value
}

function compilePattern(source) {
  // Python audit-rules use (?i) inline flags, which JS RegExp rejects.
  let flags = ''
  let pattern = String(source)
  const m = pattern.match(/^\(\?([ims]+)\)/)
  if (m) {
    flags = m[1].replace('s', '') // JS RegExp has no (?s) need here; keep i/m
    pattern = pattern.slice(m[0].length)
  }
  return new RegExp(pattern, flags)
}

export function evaluateAuditRules(records, rules) {
  const alerts = []
  for (const rec of records) {
    for (const rule of rules) {
      let matched = false
      try {
        if (rule.pattern != null) {
          const v = getField(rec, rule.match_field)
          matched = v != null && compilePattern(rule.pattern).test(String(v))
        } else if ('equals' in rule) {
          matched = getField(rec, rule.match_field) === rule.equals
        } else if (rule.gte != null) {
          const v = Number(getField(rec, rule.match_field))
          matched = Number.isFinite(v) && v >= Number(rule.gte)
        }
      } catch {
        matched = false
      }
      if (matched) {
        alerts.push({
          ruleId: rule.id,
          event: rec.event || '',
          service: rec.service || '',
          ts: rec.ts_iso || '',
          prompt: String(rec.prompt_redacted || '').slice(0, 80),
        })
      }
    }
  }
  return alerts
}

export async function fetchAuditLive(tail = 500) {
  const res = await fetch(`/api/audit-live?tail=${tail}`)
  if (!res.ok) throw new Error(`audit-live endpoint ${res.status}`)
  return res.json()
}
