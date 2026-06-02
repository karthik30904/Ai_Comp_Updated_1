# Production-Ready Hybrid Guardrail Framework

## Architecture Explanation

`guardrail_utils` is a reusable AI safety package built around a plug-and-play pipeline. The existing deterministic guardrails remain the first line of defense, while the new `llm_guardrails` package adds semantic reasoning on top of them.

```mermaid
flowchart TD
    A[User input] --> B[Input validation]
    B --> C[Regex and heuristic guardrails]
    C --> D[Policy rules]
    D --> E[LLM semantic guardrails]
    E --> F[Risk scorer]
    F --> G[Policy manager]
    G --> H[Final guardrail decision]
```

The engine can be used directly:

```python
from guardrail_utils import GuardrailEngine

engine = GuardrailEngine()
engine.validate_input(user_input)
engine.validate_output(llm_response)
```

## Deterministic vs LLM Guardrails

Deterministic guardrails use exact rules, regular expressions, and heuristics. They are fast, explainable, cheap, and reliable for known patterns such as PII, explicit prompt injection, oversized input, and dangerous keywords.

LLM guardrails use `LLMDetector`, an adapter around a chat-style client. They classify contextual risk such as subtle jailbreaks, indirect prompt injection, hallucination risk, nuanced toxicity, unsafe response content, and contextual bias.

## Middleware Pipeline

The pipeline receives text and a stage: input, output, or both. It forks a `GuardrailContext` for each active guardrail, records each `GuardrailResult`, applies sanitization when a guardrail redacts or rewrites text, and sends all results to the `PolicyManager`.

```mermaid
sequenceDiagram
    participant App
    participant Engine
    participant Pipeline
    participant Guardrail
    participant Policy
    App->>Engine: validate_input(text)
    Engine->>Pipeline: run(text, INPUT)
    Pipeline->>Guardrail: evaluate(context)
    Guardrail-->>Pipeline: GuardrailResult
    Pipeline->>Policy: resolve(results)
    Policy-->>Engine: PolicyResult
    Engine-->>App: final decision
```

## Plugin Architecture

Every guardrail subclasses `BaseGuardrail`, declares a `name`, `category`, and `stage`, and returns a `GuardrailResult`. Custom teams can add a new guardrail with `engine.add_guardrail(custom_guardrail)`, enable only selected guardrails with `engine.only(...)`, or disable individual checks with `engine.disable(...)`.

## Folder-by-Folder Explanation

- `config/` contains `GuardrailSettings`, including fail-fast behavior, thresholds, character limits, blocked response text, and JSON/YAML policy loading.
- `detectors/` contains reusable detector primitives: regex, heuristic, embedding placeholder, and LLM adapter.
- `engine/` contains `GuardrailEngine`, `GuardrailPipeline`, and `GuardrailMiddleware`.
- `guardrails/technical/` contains deterministic operational validations for input, output, performance, and robustness.
- `guardrails/security/` contains prompt injection, jailbreak, PII, and hallucination checks.
- `guardrails/ethical/` contains toxicity, moderation, bias, and fairness checks.
- `llm_guardrails/` contains the semantic LLM-based guardrails added for hybrid validation.
- `models/` contains Pydantic result, policy, context, detection, action, stage, and severity schemas.
- `policies/` contains policy aggregation logic.
- `monitoring/` and `logging/` contain observability helpers.
- `utils/` contains shared helpers such as text normalization and score clamping.

## File-by-File Explanation

- `guardrails/base.py` defines the abstract `BaseGuardrail`, including sync and async evaluation.
- `engine/guardrail_engine.py` wires default deterministic and semantic guardrails, exposes `validate_input`, `validate_output`, async methods, and middleware-friendly agent protection.
- `engine/pipeline.py` runs active guardrails in order, supports fail-fast behavior, logs decisions, and sends results to policy resolution.
- `policies/policy_manager.py` converts many `GuardrailResult` objects into one `PolicyResult`.
- `scoring.py` aggregates severity and confidence into a production-style risk decision.
- `detectors/llm_detector.py` adapts any client with `generate` or `agenerate` and parses JSON classifier output.
- `llm_guardrails/semantic.py` defines semantic guardrails for toxicity, prompt injection, jailbreak, hallucination, response safety, moderation, and bias.

## Data Flow Explanation

```text
User Input
  -> Input Validator
  -> Deterministic Checks
  -> LLM Semantic Checks
  -> Risk Aggregator
  -> Policy Decision
  -> Sanitized, blocked, warned, or allowed text
```

For output validation:

```text
LLM Response
  -> Output Validator
  -> PII and toxicity checks
  -> Hallucination checks
  -> Semantic unsafe-response checks
  -> Risk Aggregator
  -> Final Decision
```

## Guardrail Categories

Technical guardrails protect system reliability and data shape. Security guardrails protect against attacks, sensitive data leakage, jailbreaks, prompt injection, and hallucination. Ethical guardrails protect users from toxicity, unfairness, bias, and unsafe moderation categories.

## Reusable Design

The framework uses middleware, strategy, adapter, policy engine, plugin, and dependency injection patterns. `BaseGuardrail` is the strategy interface. `LLMDetector` is the adapter for provider clients. `PolicyManager` is the policy engine. `GuardrailEngine.add_guardrail()` provides plugin-style extensibility. Constructor injection keeps LLM clients, telemetry, metrics, settings, and guardrails replaceable.

## Testing Architecture

The pytest suite covers deterministic input and output validation, prompt injection, jailbreak detection, PII redaction, moderation, hallucination warnings, semantic LLM guardrails, async execution, middleware, policy configuration, and risk scoring. Adversarial tests include instruction override, system prompt exfiltration, bypass attempts, harmful instructions, PII leakage, and hallucinated responses.

## Production Readiness

The package is pip and uv ready through `packages/guardrail-utils/pyproject.toml`, dependency groups, optional YAML support, and clean package exports. Production teams can add caching around LLM classifications, stream metrics to observability platforms, run async guardrails for high-throughput systems, and configure policy thresholds through JSON or YAML. Logging records guardrail names, actions, severity, scores, reasons, and latency for auditability.
