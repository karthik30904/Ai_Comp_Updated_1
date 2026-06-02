from __future__ import annotations

from dataclasses import dataclass

from guardrail_utils.models.schemas import Detection, Severity
from guardrail_utils.utils.helpers import normalize_text


@dataclass(frozen=True)
class KeywordRule:
    name: str
    keywords: tuple[str, ...]
    severity: Severity
    reason: str
    threshold: int = 1


class HeuristicDetector:
    def __init__(self, rules: list[KeywordRule]) -> None:
        self.rules = rules

    def detect(self, text: str) -> list[Detection]:
        normalized = normalize_text(text).lower()
        detections: list[Detection] = []
        for rule in self.rules:
            hits = [keyword for keyword in rule.keywords if keyword.lower() in normalized]
            if len(hits) >= rule.threshold:
                detections.append(
                    Detection(
                        name=rule.name,
                        matched=True,
                        score=min(1.0, 0.35 + 0.15 * len(hits)),
                        severity=rule.severity,
                        reason=rule.reason,
                        evidence=hits[:6],
                    )
                )
        return detections
