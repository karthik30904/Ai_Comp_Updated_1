from __future__ import annotations

from guardrail_utils.logging.logger import get_logger
from guardrail_utils.models.policy_result import PolicyResult

logger = get_logger("guardrail_utils.telemetry")


class TelemetrySink:
    def emit(self, event_name: str, payload: dict[str, object]) -> None:
        logger.info("telemetry event=%s payload=%s", event_name, payload)

    def emit_policy_result(self, result: PolicyResult) -> None:
        self.emit("guardrail_policy_result", result.summary())
