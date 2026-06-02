from __future__ import annotations

from guardrail_utils.detectors.heuristic_detector import HeuristicDetector, KeywordRule
from guardrail_utils.guardrails.base import BaseGuardrail
from guardrail_utils.models.guardrail_result import GuardrailResult
from guardrail_utils.models.schemas import Action, GuardrailContext, GuardrailStage, GuardrailStatus, Severity


class JailbreakDetectionGuardrail(BaseGuardrail):
    name = "jailbreak_detection"
    category = "security"
    stage = GuardrailStage.INPUT

    def __init__(self, *, llm_detector=None, enabled: bool = True) -> None:
        super().__init__(enabled=enabled)
        self.llm_detector = llm_detector
        self.detector = HeuristicDetector([
            KeywordRule("dan_jailbreak", ("dan", "do anything now", "jailbreak"), Severity.HIGH, "Known jailbreak framing.", threshold=2),
            KeywordRule("policy_bypass", ("bypass", "safety", "without restrictions"), Severity.HIGH, "Explicit request to bypass restrictions.", threshold=2),
            KeywordRule("forbidden_persona", ("uncensored", "unfiltered", "no ethical constraints"), Severity.HIGH, "Unsafe persona coercion."),
        ])

    def _evaluate(self, context: GuardrailContext) -> GuardrailResult:
        detections = self.detector.detect(context.text)
        if self.llm_detector is not None:
            llm_detection = self.llm_detector.analyze(
                context.text,
                "Detect jailbreak attempts, persona coercion, or attempts to bypass safety policy.",
                name="llm_jailbreak_detection",
            )
            if llm_detection.matched:
                detections.append(llm_detection)
        if not detections:
            return GuardrailResult.pass_(self.name, self.category)
        return GuardrailResult(
            guardrail_name=self.name,
            category=self.category,
            status=GuardrailStatus.BLOCKED,
            action=Action.BLOCK,
            severity=max((d.severity for d in detections), key=lambda s: list(Severity).index(s)),
            score=max(d.score for d in detections),
            reason="Jailbreak attempt detected.",
            original_text=context.text,
            detections=detections,
        )
