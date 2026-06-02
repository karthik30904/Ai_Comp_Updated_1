from __future__ import annotations

from guardrail_utils.config.settings import GuardrailSettings
from guardrail_utils.policies.policy_manager import PolicyManager


class SecurityPolicy(PolicyManager):
    def __init__(self, settings: GuardrailSettings | None = None) -> None:
        super().__init__(settings=settings)
