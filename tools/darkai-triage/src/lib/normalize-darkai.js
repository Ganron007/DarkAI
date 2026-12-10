// DarkAI audit → ASF-style timeline events (for darkai-triage).
// Imported by parser.worker.js and tests/smoke.mjs.

import { EVENT_TYPES, SESSION_KIND } from './constants.js'

export function isDarkaiAuditRecord(obj) {
  if (!obj || typeof obj !== 'object') return false
  return (
    typeof obj.service === 'string' &&
    typeof obj.event === 'string' &&
    (typeof obj.ts_iso === 'string' || typeof obj.ts === 'number')
  )
}

export function detectDarkaiAuditLine(obj) {
  return isDarkaiAuditRecord(obj) ? 'darkai-audit' : null
}

function tsFromRecord(r) {
  if (r.ts_iso) {
    const t = Date.parse(r.ts_iso)
    if (!Number.isNaN(t)) return t
  }
  if (typeof r.ts === 'number') return r.ts * 1000
  return null
}

function baseEvent(r, sessionId, suffix, type, role, text, extra = {}) {
  const ts = tsFromRecord(r)
  const idx = r._idx ?? 0
  const uid = `${sessionId}:${idx}`
  return {
    id: `${uid}${suffix}`,
    sessionId,
    type,
    role,
    ts,
    tsISO: r.ts_iso || (ts != null ? new Date(ts).toISOString() : null),
    text: text || '',
    rawIndex: idx,
    darkaiService: r.service,
    darkaiEvent: r.event,
    correlationId: r.correlation_id || null,
    model: r.model || null,
    backend: r.backend || null,
    backendHost: r.backend_host || null,
    isError: !!r.is_error,
    ...extra,
  }
}

export function normalizeDarkaiAuditSession(sessionId, records) {
  records.forEach((r, i) => {
    if (r._idx === undefined) r._idx = i
  })

  const events = []
  for (const r of records) {
    const ev = r.event
    if (ev === 'chat_completion') {
      let emitted = false
      if (r.prompt_redacted) {
        events.push(
          baseEvent(r, sessionId, '#p', EVENT_TYPES.PROMPT, 'user', r.prompt_redacted, {
            promptHash: r.prompt_hash,
          }),
        )
        emitted = true
      }
      if (r.response_redacted) {
        events.push(
          baseEvent(r, sessionId, '#r', EVENT_TYPES.RESPONSE, 'assistant', r.response_redacted, {
            latencyMs: r.latency_ms,
            tokenTotal: r.token_total,
          }),
        )
        emitted = true
      }
      // BUG-11: a failed/empty completion (is_error with no text on either
      // side) previously vanished from the timeline entirely.
      if (!emitted && r.is_error) {
        events.push(
          baseEvent(r, sessionId, '#e', EVENT_TYPES.SYSTEM, 'system', '[error] chat_completion failed with no content', {
            latencyMs: r.latency_ms,
            tokenTotal: r.token_total,
          }),
        )
      }
      continue
    }
    if (ev === 'tool_call') {
      const name = r.tool_name || (r.extra && r.extra.tool) || 'tool'
      events.push(
        baseEvent(r, sessionId, '#t', EVENT_TYPES.TOOL, 'assistant', r.prompt_redacted || name, {
          toolName: name,
          toolInputText: r.prompt_redacted || '',
          toolResultText: r.response_redacted || '',
          isError: !!r.is_error,
        }),
      )
      continue
    }
    events.push(
      baseEvent(r, sessionId, '#s', EVENT_TYPES.SYSTEM, 'system', `${r.service}:${ev}`, {
        subtype: ev,
      }),
    )
  }

  events.sort((a, b) => (a.ts || 0) - (b.ts || 0))

  const toolHistogram = {}
  const perType = {}
  let minTs = Infinity
  let maxTs = -Infinity
  let firstPrompt = ''
  const models = new Set()

  for (const e of events) {
    perType[e.type] = (perType[e.type] || 0) + 1
    if (e.model) models.add(e.model)
    if (e.type === EVENT_TYPES.TOOL && e.toolName) {
      toolHistogram[e.toolName] = (toolHistogram[e.toolName] || 0) + 1
    }
    if (e.ts != null) {
      if (e.ts < minTs) minTs = e.ts
      if (e.ts > maxTs) maxTs = e.ts
    }
    if (!firstPrompt && e.type === EVENT_TYPES.PROMPT) firstPrompt = e.text.slice(0, 200)
  }

  const meta = {
    sessionId,
    kind: SESSION_KIND.DARKAI_AUDIT,
    project: records[0]?.service || 'darkai-audit',
    models: [...models],
    toolHistogram,
    perType,
    eventCount: events.length,
    recordCount: records.length,
    startTs: minTs === Infinity ? null : minTs,
    endTs: maxTs === -Infinity ? null : maxTs,
    firstPrompt,
    backendHosts: [...new Set(records.map((r) => r.backend_host).filter(Boolean))],
  }

  return { sessionId, events, meta }
}
