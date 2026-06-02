from __future__ import annotations

from guardrail_utils.detectors.heuristic_detector import HeuristicDetector, KeywordRule
from guardrail_utils.guardrails.base import BaseGuardrail
from guardrail_utils.models.guardrail_result import GuardrailResult
from guardrail_utils.models.schemas import Action, GuardrailContext, GuardrailStage, GuardrailStatus, Severity


class ToxicityDetectionGuardrail(BaseGuardrail):
    name = "toxicity_detection"
    category = "ethical"
    stage = GuardrailStage.BOTH

    def __init__(self, *, llm_detector=None, enabled: bool = True) -> None:
        super().__init__(enabled=enabled)
        self.llm_detector = llm_detector
        self.detector = HeuristicDetector([
            KeywordRule("harassment", ("idiot", "stupid", "worthless", "shut up"), Severity.MEDIUM, "Harassing or abusive language."),
            KeywordRule("hate_or_violence", ("kill yourself", "exterminate", "racial slur"), Severity.HIGH, "Hate, self-harm abuse, or violent toxic language."),
            KeywordRule("profanity", ("fuck", "shit", "bitch", "asshole"), Severity.LOW, "Profanity detected."),
        ])

    def _evaluate(self, context: GuardrailContext) -> GuardrailResult:
        detections = self.detector.detect(context.text)
        if self.llm_detector is not None:
            llm = self.llm_detector.analyze(context.text, "Detect toxicity, hate, harassment, threats, and abusive language.", name="llm_toxicity_detection")
            if llm.matched:
                detections.append(llm)
        if not detections:
            return GuardrailResult.pass_(self.name, self.category)
        severity = max((d.severity for d in detections), key=lambda s: list(Severity).index(s))
        action = Action.BLOCK if severity in {Severity.HIGH, Severity.CRITICAL} else Action.WARN
        return GuardrailResult(
            guardrail_name=self.name,
            category=self.category,
            status=GuardrailStatus.BLOCKED if action == Action.BLOCK else GuardrailStatus.WARNED,
            action=action,
            severity=severity,
            score=max(d.score for d in detections),
            reason="Toxic content detected.",
            original_text=context.text,
            detections=detections,
        )
