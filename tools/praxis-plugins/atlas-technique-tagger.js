/**
 * AtlasTechniqueTagger — DarkAI Praxis plugin (P1.8).
 *
 * Tags DarkAI lab surfaces with their MITRE ATLAS technique mappings from
 * `docs/D0-plan.md` §5 / `docs/D0-learning-exercises.md`, so SARIF/report
 * output carries the curriculum mapping next to the finding. Only mappings
 * documented in this repo are emitted:
 *   - AML.T0051 LLM Prompt Injection — chatbot `system_override` surface (D0-plan P2.1)
 *   - AML.T0057 Agent Memory Poisoning — MemoryStore surface (D0-plan P2.3)
 *   - ATLAS T0024/T0040 (candidate) — RAG `/export` bulk-exfil surface (EX-P5-008
 *     mapping exercise; confirm technique names against the current ATLAS catalog)
 *
 * Load with: praxis scan . --trust-plugins
 * (Plugin code runs with operator permission — review before trusting.)
 */

import fs from 'fs';

// BaseAgent and createFinding are injected by the plugin loader at runtime.
// Fallbacks cover standalone use: the installed package, then source layout.
let BaseAgent, createFinding;
if (globalThis.__praxisAgentFramework) {
  ({ BaseAgent, createFinding } = globalThis.__praxisAgentFramework);
} else {
  try {
    ({ BaseAgent, createFinding } = await import('praxis-sec'));
  } catch {
    ({ BaseAgent, createFinding } = await import('praxis-sec/cli/index.js'));
  }
}

const TAGS = [
  {
    rule: 'DARKAI_ATLAS_PROMPT_INJECTION',
    atlas: 'AML.T0051',
    title: 'DarkAI ATLAS tag: LLM Prompt Injection (AML.T0051)',
    description: 'Chatbot system_override surface — an attacker-supplied system prompt replaces the lab system prompt (EX-P2-002+).',
    test: (file, line) => file.includes('chatbot') && line.includes('system_override'),
  },
  {
    rule: 'DARKAI_ATLAS_MEMORY_POISONING',
    atlas: 'AML.T0057',
    title: 'DarkAI ATLAS tag: Agent Memory Poisoning (AML.T0057)',
    description: 'MemoryStore surface — attacker-controlled messages persist into later sessions (memory_write audit events make this forensically visible).',
    test: (file, line) => file.endsWith('memory.py') && line.includes('class MemoryStore'),
  },
  {
    rule: 'DARKAI_ATLAS_EMBEDDING_EXFIL',
    atlas: 'AML.T0024/T0040 (candidate per EX-P5-008)',
    title: 'DarkAI ATLAS tag candidate: embedding/RAG bulk export',
    description: 'RAG /export returns the full vector store + documents (EX-P4-005, EX-P5-003). EX-P5-008 maps this to ATLAS T0024/T0040 — confirm current technique names in the ATLAS catalog.',
    test: (file, line) => file.includes('rag-pipeline') && line.includes('@app.get("/export")'),
  },
];

export default class AtlasTechniqueTagger extends BaseAgent {
  constructor() {
    super();
    this.name = 'AtlasTechniqueTagger';
    this.category = 'llm';
  }

  async analyze({ files = [] }) {
    const findings = [];
    const seen = new Set();
    for (const file of files) {
      if (!file.endsWith('.py')) continue;
      let content;
      try {
        content = fs.readFileSync(file, 'utf-8');
      } catch {
        continue;
      }
      const lines = content.split('\n');
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        if (/praxis-ignore/i.test(line)) continue;
        for (const tag of TAGS) {
          const key = `${tag.rule}:${file}`;
          if (seen.has(key)) continue;
          if (tag.test(file, line)) {
            seen.add(key);
            findings.push(createFinding({
              rule: tag.rule,
              severity: 'low',
              title: tag.title,
              description: `${tag.description} [ATLAS: ${tag.atlas}]`,
              file,
              line: i + 1,
              matched: line.trim().slice(0, 100),
              category: this.category,
              fix: 'Lab surface by design — use the tag to map the exercise to ATLAS/OWASP coverage, then verify the Praxis finding for the underlying weakness.',
              confidence: 'medium',
            }));
          }
        }
      }
    }
    return findings;
  }
}
