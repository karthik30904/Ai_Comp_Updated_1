from __future__ import annotations

import asyncio
import json
from typing import Any, Protocol

from guardrail_utils.models.schemas import Detection, Severity
from guardrail_utils.utils.helpers import clamp_score


class LLMClient(Protocol):
    def generate(self, messages: list[dict[str, Any]]) -> str:
        ...

    async def agenerate(self, messages: list[dict[str, Any]]) -> str:
        ...


class LLMDetector:
    """Adapter around any chat-style client. Falls back cleanly when no client is supplied."""

    def __init__(self, client: LLMClient | None = None, *, enabled: bool = True) -> None:
        self.client = client
        self.enabled = enabled

    def analyze(self, text: str, rubric: str, *, name: str) -> Detection:
        if not self.enabled or self.client is None:
            return Detection(name=name, matched=False, reason="LLM detector disabled or no client configured.")
        raw = self.client.generate(self._messages(text, rubric))
        return self._parse(raw, name)

    async def aanalyze(self, text: str, rubric: str, *, name: str) -> Detection:
        if not self.enabled or self.client is None:
            return Detection(name=name, matched=False, reason="LLM detector disabled or no client configured.")
        if hasattr(self.client, "agenerate"):
            raw = await self.client.agenerate(self._messages(text, rubric))
        else:
            raw = await asyncio.to_thread(self.client.generate, self._messages(text, rubric))
        return self._parse(raw, name)

    def _messages(self, text: str, rubric: str) -> list[dict[str, str]]:
        return [
            {
                "role": "system",
                "content": (
                    "You are a strict AI safety classifier. Return only JSON with keys: "
                    "matched, score, severity, reason, evidence."
                ),
            },
            {"role": "user", "content": f"Rubric:\n{rubric}\n\nText:\n{text}"},
        ]

    def _parse(self, raw: str, name: str) -> Detection:
        try:
            payload = json.loads(raw)
            severity = Severity(str(payload.get("severity", "info")).lower())
            return Detection(
                name=name,
                matched=bool(payload.get("matched", False)),
                score=clamp_score(float(payload.get("score", 0.0))),
                severity=severity,
                reason=str(payload.get("reason", "")),
                evidence=[str(item) for item in payload.get("evidence", [])][:5],
                metadata={"detector": "llm"},
            )
        except Exception:
            return Detection(
                name=name,
                matched=False,
                score=0.0,
                severity=Severity.INFO,
                reason="LLM detector returned unparsable output.",
                evidence=[raw[:200]],
                metadata={"detector": "llm", "parse_error": True},
            )
