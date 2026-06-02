from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from time import perf_counter

from guardrail_utils.models.guardrail_result import GuardrailResult
from guardrail_utils.models.schemas import GuardrailContext, GuardrailStage


class BaseGuardrail(ABC):
    name: str = "base"
    category: str = "generic"
    stage: GuardrailStage = GuardrailStage.BOTH

    def __init__(self, *, enabled: bool = True) -> None:
        self.enabled = enabled

    def supports(self, stage: GuardrailStage) -> bool:
        return self.enabled and (self.stage in {GuardrailStage.BOTH, stage})

    def evaluate(self, context: GuardrailContext) -> GuardrailResult:
        started = perf_counter()
        result = self._evaluate(context)
        result.latency_ms = (perf_counter() - started) * 1000
        return result

    async def aevaluate(self, context: GuardrailContext) -> GuardrailResult:
        started = perf_counter()
        result = await self._aevaluate(context)
        result.latency_ms = (perf_counter() - started) * 1000
        return result

    @abstractmethod
    def _evaluate(self, context: GuardrailContext) -> GuardrailResult:
        ...

    async def _aevaluate(self, context: GuardrailContext) -> GuardrailResult:
        return await asyncio.to_thread(self._evaluate, context)
