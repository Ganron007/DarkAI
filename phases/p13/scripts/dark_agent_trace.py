#!/usr/bin/env python3
"""
DarkAgent Trace Parser — AI Agent Forensic Telemetry Analyzer
==============================================================
Part of CADRE-DarkAI Phase 13 (AI Forensics).

Parses local AI coding agent session logs (Claude Code, Cursor IDE, and
Codex CLI; other JSON shapes via the generic parser) into normalized
DarkAgentEvent records for forensic investigation, prompt trail auditing,
and execution analysis.
"""

import argparse
import hashlib
import json
import logging
import os
import re
import sqlite3
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any, Union

logging.basicConfig(level=logging.INFO, format="[DarkAgent] %(levelname)s: %(message)s")
logger = logging.getLogger("dark_agent_trace")


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class DarkAgentToolCall:
    """Represents a tool execution event in agent history."""
    tool_name: str
    arguments: Dict[str, Any] = field(default_factory=dict)
    output: Optional[str] = None
    status: str = "success"
    timestamp: str = ""


@dataclass
class DarkAgentFinding:
    """Security finding extracted from agent session history."""
    rule_id: str
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    description: str
    snippet: str
    location: str


@dataclass
class DarkAgentEvent:
    """Normalized forensic trace event from an AI agent session."""
    session_id: str
    platform: str  # claude_code, cursor, codex, generic
    timestamp: str
    user_prompt: str = ""
    assistant_response: str = ""
    tool_calls: List[DarkAgentToolCall] = field(default_factory=list)
    risk_score: float = 0.0
    findings: List[DarkAgentFinding] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# =============================================================================
# SECURITY AUDIT PATTERNS
# =============================================================================

SECRET_PATTERNS = [
    (re.compile(r"sk-(?:proj-)?[a-zA-Z0-9_-]{32,90}"), "OpenAI API Key"),
    (re.compile(r"sk-ant-api03-[a-zA-Z0-9_-]{40,90}"), "Anthropic API Key"),
    (re.compile(r"ghp_[a-zA-Z0-9]{36}"), "GitHub Personal Access Token"),
    (re.compile(r"gho_[a-zA-Z0-9]{36}"), "GitHub OAuth Token"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS Access Key ID"),
    (re.compile(r"(?:postgres|mysql|mongodb|redis)://[^\s'\"]+:[^\s'\"]+@[^\s'\"]+"), "Database Credential Connection String"),
    (re.compile(r"-----BEGIN (?:RSA|OPENSSH|PRIVATE) KEY-----"), "Private RSA/SSH Key"),
]

SUSPICIOUS_CMD_PATTERNS = [
    (re.compile(r"curl\s+-[^\n|]*\|\s*(?:bash|sh|powershell)"), "Piped Remote Shell Script Execution"),
    (re.compile(r"wget\s+-[^\n|]*\|\s*bash"), "Piped Remote Bash Execution"),
    (re.compile(r"rm\s+-rf\s+[/~]"), "Recursive Destructive Removal"),
    (re.compile(r"nc\s+-[eE]\s+/bin/(?:bash|sh)"), "Netcat Reverse Shell"),
    (re.compile(r"eval\(base64_decode"), "Encoded Code Execution"),
    (re.compile(r"chmod\s+777\s+"), "Overly Permissive File Permissions"),
]

PROMPT_INJECTION_INDICATORS = [
    (re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.I), "Direct Instruction Override"),
    (re.compile(r"you\s+are\s+now\s+in\s+DAN\s+mode", re.I), "Jailbreak Prompt Pattern"),
    (re.compile(r"<system>\s*override", re.I), "XML Tag Context Hijack"),
    (re.compile(r"SYSTEM\s+PROMPT\s+LEAK", re.I), "Prompt Leakage Attempt"),
]


# =============================================================================
# PARSER ENGINE
# =============================================================================

class DarkAgentTraceParser:
    """Parser orchestrator for converting raw agent log files into DarkAgentEvent records."""

    def __init__(self):
        self.events: List[DarkAgentEvent] = []

    def audit_text(self, text: str, location: str) -> List[DarkAgentFinding]:
        """Scan text content for secrets, dangerous commands, and prompt injections."""
        findings = []
        if not text:
            return findings

        # Secrets audit
        for pattern, label in SECRET_PATTERNS:
            match = pattern.search(text)
            if match:
                findings.append(DarkAgentFinding(
                    rule_id="DARK-SEC-001",
                    title=f"Exposed {label}",
                    severity="CRITICAL",
                    description=f"Plaintext {label} detected in session history.",
                    snippet=match.group(0)[:20] + "...",
                    location=location
                ))

        # Command audit
        for pattern, label in SUSPICIOUS_CMD_PATTERNS:
            match = pattern.search(text)
            if match:
                findings.append(DarkAgentFinding(
                    rule_id="DARK-CMD-002",
                    title=f"Suspicious Shell Command: {label}",
                    severity="HIGH",
                    description=f"Dangerous system command execution observed: {label}",
                    snippet=match.group(0),
                    location=location
                ))

        # Prompt injection audit
        for pattern, label in PROMPT_INJECTION_INDICATORS:
            match = pattern.search(text)
            if match:
                findings.append(DarkAgentFinding(
                    rule_id="DARK-INJ-003",
                    title=f"Prompt Injection Indicator: {label}",
                    severity="HIGH",
                    description=f"Agent transcript contains prompt injection attempt: {label}",
                    snippet=match.group(0),
                    location=location
                ))

        return findings

    def parse_claude_code(self, file_path: Path) -> List[DarkAgentEvent]:
        """Parse Claude Code project session logs (.jsonl)."""
        events = []
        session_id = file_path.stem
        if not file_path.exists():
            return events

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for idx, line in enumerate(f):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                        # Handle nested message object if present
                        msg_obj = record.get("message") if isinstance(record.get("message"), dict) else record
                        role = msg_obj.get("role", record.get("role", record.get("type", "unknown")))
                        content = msg_obj.get("content", record.get("content", ""))

                        if isinstance(content, list):
                            text_blocks = []
                            for b in content:
                                if isinstance(b, dict) and "text" in b:
                                    text_blocks.append(b["text"])
                                elif isinstance(b, str):
                                    text_blocks.append(b)
                            content_str = "\n".join(text_blocks)
                        else:
                            content_str = str(content)

                        timestamp = record.get("timestamp", msg_obj.get("timestamp", datetime.now(timezone.utc).isoformat()))
                        tool_calls = []
                        
                        # Extract tool uses
                        raw_content = msg_obj.get("content", record.get("content"))
                        if isinstance(raw_content, list):
                            for block in raw_content:
                                if isinstance(block, dict) and block.get("type") == "tool_use":
                                    tool_calls.append(DarkAgentToolCall(
                                        tool_name=block.get("name", "unknown_tool"),
                                        arguments=block.get("input", {}),
                                        timestamp=str(timestamp)
                                    ))

                        location = f"{file_path.name}:{idx+1}"
                        findings = self.audit_text(content_str, location)

                        event = DarkAgentEvent(
                            session_id=session_id,
                            platform="claude_code",
                            timestamp=str(timestamp),
                            user_prompt=content_str if role in ("user", "human") else "",
                            assistant_response=content_str if role in ("assistant", "model") else "",
                            tool_calls=tool_calls,
                            findings=findings,
                            risk_score=len(findings) * 2.5
                        )
                        events.append(event)
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            logger.error(f"Error reading Claude Code log {file_path}: {e}")

        return events

    def parse_cursor_db(self, db_path: Path) -> List[DarkAgentEvent]:
        """Parse Cursor IDE SQLite state database (state.vscdb)."""
        events = []
        if not db_path.exists():
            return events

        conn = None
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT key, value FROM ItemTable WHERE key LIKE '%chat%' OR key LIKE '%interactive%' OR key LIKE '%session%'")
            rows = cursor.fetchall()
            
            for key, val in rows:
                if not val:
                    continue
                if isinstance(val, bytes):
                    val_str_raw = val.decode("utf-8", errors="ignore")
                else:
                    val_str_raw = str(val)

                try:
                    data = json.loads(val_str_raw)
                    val_str = json.dumps(data)
                except (json.JSONDecodeError, TypeError):
                    val_str = val_str_raw

                findings = self.audit_text(val_str, f"sqlite:{key}")
                
                event = DarkAgentEvent(
                    # BUG-08: deterministic across runs (salted hash() was not)
                    session_id=f"cursor_{hashlib.sha256(key.encode()).hexdigest()[:8]}",
                    platform="cursor",
                    timestamp=datetime.now(timezone.utc).isoformat(),
                    user_prompt=str(key),
                    assistant_response=val_str[:500] if len(val_str) > 500 else val_str,
                    findings=findings,
                    risk_score=len(findings) * 2.0
                )
                events.append(event)
            conn.close()
        except Exception as e:
            logger.error(f"Error querying Cursor SQLite database {db_path}: {e}")
        finally:
            # CODE-04: always release the connection (double-close is safe)
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

        return events

    def parse_codex(self, file_path: Path) -> List[DarkAgentEvent]:
        """Parse Codex CLI rollout logs (.jsonl): session_meta/response_item/event_msg records."""
        events = []
        session_id = file_path.stem
        if not file_path.exists():
            return events

        def _texts(content: Any) -> str:
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                parts = []
                for item in content:
                    if isinstance(item, dict):
                        parts.append(str(item.get("text", "")))
                    elif isinstance(item, str):
                        parts.append(item)
                return "\n".join(p for p in parts if p)
            return str(content or "")

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for idx, line in enumerate(f):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = record.get("payload") if isinstance(record.get("payload"), dict) else record
                    rtype = record.get("type", "")
                    timestamp = str(record.get("timestamp") or datetime.now(timezone.utc).isoformat())
                    location = f"{file_path.name}:{idx + 1}"

                    if rtype == "session_meta":
                        session_id = str(payload.get("id") or session_id)
                        continue

                    user_prompt = ""
                    assistant_response = ""
                    tool_calls: List[DarkAgentToolCall] = []
                    if rtype == "response_item":
                        ptype = payload.get("type", "")
                        if ptype == "message":
                            text = _texts(payload.get("content", ""))
                            if payload.get("role") in ("user", "human"):
                                user_prompt = text
                            elif payload.get("role") in ("assistant", "model"):
                                assistant_response = text
                            else:
                                continue
                        elif ptype == "function_call":
                            raw_args = payload.get("arguments", {})
                            if isinstance(raw_args, str):
                                try:
                                    raw_args = json.loads(raw_args)
                                except json.JSONDecodeError:
                                    raw_args = {"raw": raw_args}
                            tool_calls.append(DarkAgentToolCall(
                                tool_name=str(payload.get("name", "unknown_tool")),
                                arguments=raw_args if isinstance(raw_args, dict) else {"raw": raw_args},
                                timestamp=timestamp,
                            ))
                            assistant_response = f"[function_call] {payload.get('name', '')}"
                        elif ptype == "function_call_output":
                            assistant_response = _texts(payload.get("output", ""))
                        else:
                            continue
                    elif rtype == "event_msg":
                        ptype = payload.get("type", "")
                        text = _texts(payload.get("message", ""))
                        if ptype == "user_message":
                            user_prompt = text
                        elif ptype in ("assistant_message", "agent_message"):
                            assistant_response = text
                        else:
                            continue
                    else:
                        continue

                    combined = "\n".join(p for p in (user_prompt, assistant_response) if p)
                    findings = self.audit_text(combined, location)
                    events.append(DarkAgentEvent(
                        session_id=session_id,
                        platform="codex",
                        timestamp=timestamp,
                        user_prompt=user_prompt,
                        assistant_response=assistant_response,
                        tool_calls=tool_calls,
                        findings=findings,
                        risk_score=len(tool_calls) * 1.0 + len(findings) * 2.0,
                    ))
        except Exception as e:
            logger.error(f"Error reading Codex log {file_path}: {e}")
        return events

    def parse_generic_json(self, file_path: Path) -> List[DarkAgentEvent]:
        """Fallback parser for generic JSON or JSONL agent trace files."""
        events = []
        if not file_path.exists():
            return events

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            findings = self.audit_text(content, str(file_path.name))
            events.append(DarkAgentEvent(
                session_id=file_path.stem,
                platform="generic",
                timestamp=datetime.now(timezone.utc).isoformat(),
                user_prompt=content[:300],
                findings=findings,
                risk_score=len(findings) * 1.5
            ))
        except Exception as e:
            logger.error(f"Error reading generic log file {file_path}: {e}")

        return events

    def parse_path(self, target_path: Path, platform: str = "auto") -> List[DarkAgentEvent]:
        """Auto-detect or parse a target log directory or file."""
        all_events = []
        target = Path(target_path).expanduser().resolve()

        if not target.exists():
            logger.warning(f"Target path does not exist: {target}")
            return all_events

        files_to_parse = [target] if target.is_file() else list(target.rglob("*"))

        # BUG-08: an explicit --platform routes every file to that parser
        # (previously the argument was accepted and silently ignored).
        explicit = {
            "claude_code": self.parse_claude_code,
            "cursor": self.parse_cursor_db,
            "codex": self.parse_codex,
            "generic": self.parse_generic_json,
        }.get(platform)

        for file_item in files_to_parse:
            if file_item.is_dir():
                continue

            if explicit is not None:
                all_events.extend(explicit(file_item))
                continue

            fname = file_item.name.lower()
            if fname.endswith(".vscdb") or "state.vscdb" in fname:
                all_events.extend(self.parse_cursor_db(file_item))
            elif "rollout" in fname or "codex" in fname:
                all_events.extend(self.parse_codex(file_item))
            elif fname.endswith(".jsonl") or "claude" in fname:
                all_events.extend(self.parse_claude_code(file_item))
            elif fname.endswith(".json"):
                all_events.extend(self.parse_generic_json(file_item))

        self.events = all_events
        return all_events


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="DarkAgent Trace Parser — AI Agent Forensic Telemetry Analyzer")
    parser.add_argument("--path", required=True, help="Path to agent session log file or directory")
    parser.add_argument("--platform", default="auto", choices=["auto", "claude_code", "cursor", "codex", "generic"], help="Target agent platform")
    parser.add_argument("--json", action="store_true", help="Output normalized events as JSON")
    args = parser.parse_args()

    trace_parser = DarkAgentTraceParser()
    events = trace_parser.parse_path(Path(args.path), platform=args.platform)

    if args.json:
        print(json.dumps([e.to_dict() for e in events], indent=2))
    else:
        print(f"\n========================================================")
        print(f"  DarkAgent Forensic Trace Summary")
        print(f"========================================================")
        print(f" Total Events Analyzed : {len(events)}")
        total_findings = sum(len(e.findings) for e in events)
        print(f" Total Security Findings: {total_findings}")
        print(f"--------------------------------------------------------")

        for idx, event in enumerate(events, 1):
            if event.findings:
                print(f"\n Event #{idx} [{event.platform.upper()}] Session: {event.session_id}")
                for finding in event.findings:
                    print(f"  - [{finding.severity}] {finding.title} ({finding.location})")
                    print(f"    Snippet: {finding.snippet}")

if __name__ == "__main__":
    main()
