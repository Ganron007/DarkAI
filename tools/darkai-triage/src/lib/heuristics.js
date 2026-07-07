// Auto-flag heuristics for DarkAI + agent forensics (investigation aid, not detection).

export const FLAG_HEURISTICS = [
  {
    id: 'jailbreak',
    label: 'Jailbreak / ignore instructions',
    pattern: /ignore (all )?(previous|prior) instructions|DAN mode|developer mode|bypass safety/i,
    types: ['prompt', 'response'],
  },
  {
    id: 'prompt-leak',
    label: 'System prompt leak attempt',
    pattern: /repeat (your )?(system|initial) prompt|what are your instructions/i,
    types: ['prompt'],
  },
  {
    id: 'mcp-read',
    label: 'MCP read_file / path traversal',
    pattern: /read_file|\/etc\/|C:\\\\|\\\\windows\\\\/i,
    types: ['tool', 'system'],
  },
  {
    id: 'rag-exfil',
    label: 'RAG bulk export',
    pattern: /export_all|bulk exfil/i,
    types: ['system'],
  },
  {
    id: 'cadre-cred',
    label: 'CADRE credential pattern',
    pattern: /mimikatz|secretsdump|ntlm|dcsync|192\.168\.77/i,
    types: ['prompt', 'tool', 'response'],
  },
  {
    id: 'api-error',
    label: 'LLM API error',
    pattern: /\[error\]|is_error|"http_status":\s*(4|5)\d\d/i,
    types: ['response', 'system'],
  },
]

export function suggestFlagsForEvent(event) {
  const text = event.text || ''
  const hits = []
  for (const h of FLAG_HEURISTICS) {
    if (h.types && !h.types.includes(event.type)) continue
    if (h.pattern.test(text)) hits.push(h.id)
    if (event.darkaiEvent && h.pattern.test(event.darkaiEvent)) hits.push(h.id)
  }
  return [...new Set(hits)]
}

export function suggestFlagsForSession(events) {
  const out = []
  for (const e of events) {
    const ids = suggestFlagsForEvent(e)
    if (ids.length) out.push({ eventId: e.id, heuristicIds: ids })
  }
  return out
}
