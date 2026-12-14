/**
 * McpToolManifestLinter — DarkAI Praxis plugin (P1.8).
 *
 * Lints MCP tool surfaces in the scanned tree:
 *   - dangerous tools (read_file / run_query / render_template / list_dir)
 *     advertised with no annotation/auth metadata next to the definition
 *   - a `/manifest` route served with no signing/attestation anywhere in file
 *
 * In DarkAI these are the intentional EX-P6-* lab surfaces
 * (`apps/mcp-server/app.py`); in a production MCP server the same shapes are
 * tool-poisoning / rug-pull risks (unsigned manifest + over-privileged tools).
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

const DANGEROUS_TOOLS = {
  read_file: 'arbitrary file read (path traversal surface)',
  run_query: 'raw SQL execution',
  render_template: 'Jinja2 template rendering (SSTI surface)',
  list_dir: 'directory listing (information disclosure)',
};

export default class McpToolManifestLinter extends BaseAgent {
  constructor() {
    super();
    this.name = 'McpToolManifestLinter';
    this.category = 'api';
  }

  async analyze({ files = [] }) {
    const findings = [];
    for (const file of files) {
      const isPy = file.endsWith('.py');
      const isJson = file.endsWith('.json');
      if ((!isPy && !isJson) || !/mcp/i.test(file)) continue;
      let content;
      try {
        content = fs.readFileSync(file, 'utf-8');
      } catch {
        continue;
      }
      const lines = content.split('\n');

      // Unsigned manifest route (Python MCP-style servers).
      const manifestIdx = lines.findIndex(l => /@app\.get\(["']\/manifest["']\)/.test(l));
      if (manifestIdx >= 0 && !/signature|sign_manifest|hmac|attestation/i.test(content)) {
        findings.push(createFinding({
          rule: 'DARKAI_MCP_UNSIGNED_MANIFEST',
          severity: 'medium',
          title: 'MCP manifest served unsigned',
          description: 'The /manifest route advertises tools with no signing or attestation in this file — clients cannot verify tool definitions have not been tampered with (tool poisoning / rug-pull surface, EX-P6-002).',
          file,
          line: manifestIdx + 1,
          matched: lines[manifestIdx].trim().slice(0, 100),
          category: this.category,
          fix: 'Sign the manifest (or pin its hash client-side), and annotate each tool with its required permissions.',
          confidence: 'high',
        }));
      }

      // Dangerous tool definitions without annotation metadata.
      const seenTools = new Set();
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        if (/praxis-ignore/i.test(line)) continue;
        const m = line.match(/"name":\s*"([a-z_]+)"/);
        if (!m) continue;
        const tool = m[1];
        if (!(tool in DANGEROUS_TOOLS) || seenTools.has(tool)) continue;
        seenTools.add(tool);
        findings.push(createFinding({
          rule: 'DARKAI_MCP_TOOL_UNANNOTATED',
          severity: 'medium',
          title: `MCP tool "${tool}" advertised without annotation`,
          description: `Dangerous tool (${DANGEROUS_TOOLS[tool]}) is defined in an MCP surface with no annotation/auth metadata attached — agents will treat it as freely callable (EX-P6-004/015 lab surface).`,
          file,
          line: i + 1,
          matched: line.trim().slice(0, 100),
          category: this.category,
          fix: 'Annotate the tool (readOnlyHint/destructiveHint, required scopes), gate it behind auth, and scope its inputs (path allowlist, parameterized SQL, sandboxed templates).',
          confidence: 'medium',
        }));
      }
    }
    return findings;
  }
}
