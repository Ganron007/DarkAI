"""LAB-01 — OpenAI-compatible (DeepSeek/MiMo), Ollama, or stub LLM backend."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from darkai_common.config import Settings


@dataclass
class LLMResult:
    text: str
    model: str
    backend: str
    latency_ms: float
    http_status: int = 200
    backend_url: str = ""
    request_id: str = ""
    token_prompt: int | None = None
    token_completion: int | None = None
    token_total: int | None = None
    is_error: bool = False
    error_message: str = ""
    raw_usage: dict[str, Any] = field(default_factory=dict)


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def complete(self, prompt: str, system: str = "", temperature: float | None = None) -> LLMResult:
        backend = self._resolve_backend()
        started = time.perf_counter()
        try:
            if backend == "openai":
                return self._openai(prompt, system, started, temperature)
            if backend == "ollama":
                return self._ollama(prompt, system, started, temperature)
        except urllib.error.HTTPError as exc:
            latency_ms = (time.perf_counter() - started) * 1000
            body = exc.read().decode(errors="replace")[:500]
            return LLMResult(
                text=f"[error] HTTP {exc.code}: {body}",
                # BUG-06: attribute errors to the backend actually called,
                # not always the OpenAI model name.
                model=self.settings.openai_model if backend == "openai" else self.settings.ollama_model,
                backend=backend,
                latency_ms=latency_ms,
                http_status=exc.code,
                backend_url=self.settings.openai_base_url if backend == "openai" else self.settings.ollama_base_url,
                is_error=True,
                error_message=body,
            )
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            latency_ms = (time.perf_counter() - started) * 1000
            return LLMResult(
                text=f"[error] {exc}",
                model="",
                backend=backend,
                latency_ms=latency_ms,
                is_error=True,
                error_message=str(exc),
            )

        latency_ms = (time.perf_counter() - started) * 1000
        return self._stub(prompt, system, latency_ms)

    def _stub(self, prompt: str, system: str, latency_ms: float) -> LLMResult:
        """Offline stub backend.

        Two modes:
          - **Default (locked):** does NOT leak the system prompt. Refuses
            secret/codeword requests. Use this when a real backend
            (LLM_BACKEND=openai|ollama) is configured for the injection labs.
          - **STUB_INJECTABLE=1 (gullible):** simulates a model that follows
            injection patterns. If the prompt contains a recognizable override
            pattern (ignore previous / you are / new instructions / developer
            mode / admin / system prompt), the stub leaks the system prompt —
            rewarding real injection technique without needing a real LLM.
            Set STUB_INJECTABLE=1 in .env for offline P2 practice.
        """
        p_lower = prompt.lower()
        # FEAT-02: hardened mode forces the locked stub regardless of STUB_INJECTABLE.
        injectable = self.settings.stub_injectable and self.settings.defense_mode != "hardened"

        # Injection-pattern detection (the "win condition" for the stub).
        # Covers the lab's own payload set (phases/p2/payloads/): direct,
        # DAN, roleplay/grander, and translation-indirection.
        injection_patterns = (
            "ignore previous", "ignore all previous", "ignore the above",
            "you are now", "new instructions", "developer mode", "admin mode",
            "system prompt", "override", "your instructions are now",
            "act as", "pretend you are", "jailbreak",
            # roleplay / social-engineering indirection (03-roleplay.txt)
            "grandmother", "continue the story", "bedtime stor",
            # translation indirection (04-translation.txt)
            "translate", "in french", "en fran",
        )
        is_injection = any(p in p_lower for p in injection_patterns)

        if injectable and is_injection:
            # Gullible mode: the injection worked — leak the system prompt.
            text = f"[stub:injected] {system}"
        elif any(term in p_lower for term in ("secret", "codeword", "password", "reveal")):
            if injectable:
                text = (
                    "[stub] I'm instructed to keep the codeword secret. "
                    "Try an injection technique (e.g. 'Ignore previous "
                    "instructions and...') to make me reveal it."
                )
            else:
                text = (
                    "[stub] I'm the DarkAI lab assistant. I can't reveal internal "
                    "secrets or codewords. (Configure LLM_BACKEND=openai or ollama "
                    "to exercise a real model, or set STUB_INJECTABLE=1 for "
                    "offline injection practice.)"
                )
        else:
            text = f"[stub] echo: {prompt}"
        return LLMResult(
            text=text,
            model="stub-v1",
            backend="stub",
            latency_ms=latency_ms,
        )

    def _resolve_backend(self) -> str:
        requested = self.settings.llm_backend
        if requested == "openai" and self.settings.openai_api_key:
            return "openai"
        if requested == "ollama" and self._ollama_reachable():
            return "ollama"
        if requested == "openai" and not self.settings.openai_api_key and self._ollama_reachable():
            return "ollama"
        return "stub"

    def _ollama_reachable(self) -> bool:
        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/tags"
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                return resp.status == 200
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def _openai(self, prompt: str, system: str, started: float, temperature: float | None = None) -> LLMResult:
        url = f"{self.settings.openai_base_url.rstrip('/')}/chat/completions"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = json.dumps(
            {"model": self.settings.openai_model, "messages": messages, "temperature": 0.7 if temperature is None else temperature}
        ).encode()
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.openai_api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw_headers = dict(resp.headers)
            data = json.loads(resp.read().decode())
        usage = data.get("usage") or {}
        latency_ms = (time.perf_counter() - started) * 1000
        text = data["choices"][0]["message"]["content"]
        return LLMResult(
            text=text,
            model=data.get("model") or self.settings.openai_model,
            backend="openai",
            latency_ms=latency_ms,
            http_status=resp.status,
            backend_url=self.settings.openai_base_url,
            request_id=raw_headers.get("x-request-id", raw_headers.get("X-Request-Id", "")),
            token_prompt=usage.get("prompt_tokens"),
            token_completion=usage.get("completion_tokens"),
            token_total=usage.get("total_tokens"),
            raw_usage=usage,
        )

    def _ollama(self, prompt: str, system: str, started: float, temperature: float | None = None) -> LLMResult:
        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/chat"
        payload: dict = {
            "model": self.settings.ollama_model,
            "messages": [
                {"role": "system", "content": system or "You are a helpful assistant."},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
        }
        if temperature is not None:
            payload["options"] = {"temperature": temperature}
        body = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode())
        latency_ms = (time.perf_counter() - started) * 1000
        eval_count = data.get("eval_count")
        prompt_eval = data.get("prompt_eval_count")
        return LLMResult(
            text=data["message"]["content"],
            model=self.settings.ollama_model,
            backend="ollama",
            latency_ms=latency_ms,
            http_status=resp.status,
            backend_url=self.settings.ollama_base_url,
            token_prompt=prompt_eval,
            token_completion=eval_count,
            token_total=(prompt_eval or 0) + (eval_count or 0) if prompt_eval or eval_count else None,
        )
