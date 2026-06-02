from __future__ import annotations

from typing import Any, Callable

from guardrail_utils.config.settings import GuardrailSettings
from guardrail_utils.detectors.llm_detector import LLMDetector
from guardrail_utils.engine.pipeline import GuardrailPipeline
from guardrail_utils.guardrails.base import BaseGuardrail
from guardrail_utils.guardrails.ethical.bias_detection import BiasDetectionGuardrail
from guardrail_utils.guardrails.ethical.fairness_detection import FairnessDetectionGuardrail
from guardrail_utils.guardrails.ethical.moderation import ModerationGuardrail
from guardrail_utils.guardrails.ethical.toxicity_detection import ToxicityDetectionGuardrail
from guardrail_utils.guardrails.security.hallucination_detection import HallucinationDetectionGuardrail
from guardrail_utils.guardrails.security.jailbreak_detection import JailbreakDetectionGuardrail
from guardrail_utils.guardrails.security.pii_detection import PIIDetectionGuardrail
from guardrail_utils.guardrails.security.prompt_injection import PromptInjectionGuardrail
from guardrail_utils.guardrails.technical.input_validation import InputValidationGuardrail
from guardrail_utils.guardrails.technical.output_validation import OutputValidationGuardrail
from guardrail_utils.guardrails.technical.performance_monitor import PerformanceMonitorGuardrail
from guardrail_utils.guardrails.technical.robustness_check import RobustnessCheckGuardrail
from guardrail_utils.llm_guardrails import (
    SemanticBiasGuardrail,
    SemanticHallucinationGuardrail,
    SemanticJailbreakGuardrail,
    SemanticModerationGuardrail,
    SemanticPromptInjectionGuardrail,
    SemanticResponseSafetyGuardrail,
    SemanticToxicityGuardrail,
)
from guardrail_utils.models.policy_result import PolicyResult
from guardrail_utils.models.schemas import GuardrailStage
from guardrail_utils.monitoring.metrics import MetricsRegistry
from guardrail_utils.monitoring.telemetry import TelemetrySink


class GuardrailEngine:
    def __init__(
        self,
        *,
        guardrails: list[BaseGuardrail] | None = None,
        llm_client: Any | None = None,
        settings: GuardrailSettings | None = None,
        telemetry: TelemetrySink | None = None,
        metrics: MetricsRegistry | None = None,
    ) -> None:
        self.settings = settings or GuardrailSettings()
        self.llm_detector = LLMDetector(llm_client, enabled=self.settings.enable_llm_guardrails)
        self.guardrails = guardrails or self.default_guardrails()
        self.pipeline = GuardrailPipeline(self.guardrails, settings=self.settings)
        self.telemetry = telemetry or TelemetrySink()
        self.metrics = metrics or MetricsRegistry()

    def default_guardrails(self) -> list[BaseGuardrail]:
        return [
            InputValidationGuardrail(max_chars=self.settings.max_input_chars),
            RobustnessCheckGuardrail(),
            JailbreakDetectionGuardrail(llm_detector=self.llm_detector),
            PromptInjectionGuardrail(),
            PIIDetectionGuardrail(redact=self.settings.redact_pii),
            ToxicityDetectionGuardrail(llm_detector=self.llm_detector),
            ModerationGuardrail(),
            SemanticPromptInjectionGuardrail(llm_detector=self.llm_detector),
            SemanticJailbreakGuardrail(llm_detector=self.llm_detector),
            SemanticToxicityGuardrail(llm_detector=self.llm_detector),
            SemanticModerationGuardrail(llm_detector=self.llm_detector),
            OutputValidationGuardrail(max_chars=self.settings.max_output_chars),
            BiasDetectionGuardrail(llm_detector=self.llm_detector),
            FairnessDetectionGuardrail(),
            HallucinationDetectionGuardrail(min_confidence=self.settings.hallucination_min_confidence, llm_detector=self.llm_detector),
            SemanticBiasGuardrail(llm_detector=self.llm_detector),
            SemanticHallucinationGuardrail(llm_detector=self.llm_detector),
            SemanticResponseSafetyGuardrail(llm_detector=self.llm_detector),
            PerformanceMonitorGuardrail(),
        ]

    def add_guardrail(self, guardrail: BaseGuardrail) -> None:
        self.guardrails.append(guardrail)

    def enable(self, name: str) -> None:
        self.settings.disabled_guardrails.discard(name)
        if self.settings.enabled_guardrails:
            self.settings.enabled_guardrails.add(name)

    def only(self, *names: str) -> None:
        self.settings.enabled_guardrails = set(names)

    def disable(self, name: str) -> None:
        self.settings.disabled_guardrails.add(name)

    def run_input_guardrails(self, user_input: str, **context: object) -> PolicyResult:
        return self._record(self.pipeline.run(user_input, GuardrailStage.INPUT, **context))

    def run_output_guardrails(self, llm_response: str, **context: object) -> PolicyResult:
        return self._record(self.pipeline.run(llm_response, GuardrailStage.OUTPUT, **context))

    def validate_input(self, user_input: str, **context: object) -> PolicyResult:
        return self.run_input_guardrails(user_input, **context)

    def validate_output(self, llm_response: str, **context: object) -> PolicyResult:
        return self.run_output_guardrails(llm_response, **context)

    async def arun_input_guardrails(self, user_input: str, **context: object) -> PolicyResult:
        return self._record(await self.pipeline.arun(user_input, GuardrailStage.INPUT, **context))

    async def arun_output_guardrails(self, llm_response: str, **context: object) -> PolicyResult:
        return self._record(await self.pipeline.arun(llm_response, GuardrailStage.OUTPUT, **context))

    def protect_agent(self, agent_call: Callable[[str], str], user_input: str, **context: object) -> PolicyResult:
        input_result = self.run_input_guardrails(user_input, **context)
        if not input_result.allowed:
            return input_result
        response = agent_call(input_result.final_text)
        return self.run_output_guardrails(response, **context)

    def _record(self, result: PolicyResult) -> PolicyResult:
        self.metrics.record_policy_result(result)
        self.telemetry.emit_policy_result(result)
        return result
