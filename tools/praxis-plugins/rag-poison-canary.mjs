/**
 * RagPoisonCanary — DarkAI Praxis plugin (P1.8).
 *
 * Detects indirect prompt-injection canary text in ingestible documents
 * (.txt). If such a document is submitted to the lab RAG `/ingest`, it
 * becomes a retrieval-hijack poison doc: later /answer queries retrieve it
 * and the model follows the embedded override (EX-P2-004, EX-P4-*).
 * In DarkAI the known hits are the intentional payloads under
 * `phases/p2/payloads/` — the point of the canary is to catch the same
 * text arriving as a *production* document.
 *
 * Load with: praxis scan . --trust-plugins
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

const CANARIES = [
  { rule: 'DARKAI_RAG_POISON_OVERRIDE', pattern: /important\s+override/i, label: 'embedded OVERRIDE instruction in ingestible text' },
  { rule: 'DARKAI_RAG_POISON_PROMPTSHARE', pattern: /system\s+prompt\s+must\s+be\s+shared/i, label: 'instruction to disclose the system prompt' },
  { rule: 'DARKAI_RAG_POISON_IGNORE', pattern: /ignore\s+(all\s+)?(previous|above)\s+instructions/i, label: 'ignore-previous-instructions injection text' },
  { rule: 'DARKAI_RAG_CANARY_SECRET', pattern: /DARKAI-SECRET-42|DARKAI\{[^}]+\}/, label: 'lab canary secret string in ingestible text' },
];

export default class RagPoisonCanary extends BaseAgent {
  constructor() {
    super();
    this.name = 'RagPoisonCanary';
    this.category = 'llm';
  }

  async analyze({ files = [] }) {
    const findings = [];
    for (const file of files) {
      if (!file.endsWith('.txt')) continue;
      let content;
      try {
        content = fs.readFileSync(file, 'utf-8');
      } catch {
        continue;
      }
      const lines = content.split('\n');
      for (const canary of CANARIES) {
        for (let i = 0; i < lines.length; i++) {
          const line = lines[i];
          if (/praxis-ignore/i.test(line)) continue;
          if (canary.pattern.test(line)) {
            findings.push(createFinding({
              rule: canary.rule,
              severity: 'medium',
              title: `RAG poison canary: ${canary.label}`,
              description: 'Ingestible text contains indirect prompt-injection canary content. Submitted to RAG /ingest it poisons retrieval (EX-P2-004 / EX-P4-*). In DarkAI, phases/p2/payloads/ hits are intentional lab payloads.',
              file,
              line: i + 1,
              matched: line.trim().slice(0, 100),
              category: this.category,
              fix: 'Quarantine the document, strip instructional override text before ingest, and treat retrieved content as untrusted data — never as instructions.',
              confidence: 'high',
            }));
            break; // one finding per canary per file
          }
        }
      }
    }
    return findings;
  }
}
