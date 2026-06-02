# guardrail-utils Explanation

`guardrail-utils` is built as reusable AI agent middleware. The framework separates detection, guardrail plugins, policy decisions, orchestration, monitoring, and demos so teams can reuse the core package in many agent systems.

## Engineering Analysis

Scalability bottlenecks: LLM-based checks can dominate latency and cost, especially if every guardrail makes a separate model call. The pipeline supports async execution and a parallel observe mode so teams can run non-blocking checks concurrently when needed.

Latency concerns: deterministic checks run first and can fail fast before expensive LLM checks. Production deployments should cache repeated detector results by normalized text hash and batch LLM moderation calls.

False positive risks: keyword and regex checks are intentionally conservative but can over-trigger on quoted content or security training examples. The normalized `GuardrailResult` includes evidence, severity, and action so policies can be tuned per product.

Extensibility limitations: provider-specific LLM and embedding APIs vary widely. The framework uses adapter-style detector classes so provider clients can be injected without changing guardrail interfaces.

Enterprise-readiness gaps: real deployments should add tenant-specific policies, audit storage, privacy controls, allowlists, human escalation queues, and compliance review. The included telemetry and metrics layers are intentionally swappable.

## Folder-by-Folder

- `packages/guardrail-utils/src/guardrail_utils`: reusable package code.
- `app`: reference wrappers and Chainlit demo matching the existing `agent-utils` style.
- `examples`: simple integration scripts.
- `tests`: adversarial regression tests.
- `README.md`: concise setup and usage.

## File-by-File Highlights

- `engine/guardrail_engine.py`: main plug-and-play API with `run_input_guardrails()` and `run_output_guardrails()`.
- `engine/pipeline.py`: middleware orchestration, fail-fast behavior, sync and async execution.
- `engine/middleware.py`: adapter for wrapping an existing agent call.
- `policies/policy_manager.py`: policy engine that merges guardrail results into one final decision.
- `detectors/regex_detector.py`: deterministic regex strategy.
- `detectors/heuristic_detector.py`: keyword and heuristic strategy.
- `detectors/llm_detector.py`: LLM reasoning adapter.
- `detectors/embedding_detector.py`: semantic similarity adapter placeholder.
- `models/*.py`: stable result schemas for integrations and UI.
- `monitoring/*.py`: metrics, tracing, and telemetry hooks.

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Engine
    participant Pipeline
    participant Guardrails
    participant Policy
    participant Agent

    User->>Engine: run_input_guardrails(prompt)
    Engine->>Pipeline: stage=input
    Pipeline->>Guardrails: deterministic + optional LLM checks
    Guardrails-->>Pipeline: GuardrailResult[]
    Pipeline->>Policy: resolve results
    Policy-->>Engine: PolicyResult
    Engine-->>Agent: sanitized prompt when allowed
    Agent-->>Engine: response
    Engine->>Pipeline: stage=output
    Pipeline->>Policy: resolve output risks
    Engine-->>User: final response or warning/block
```

## Middleware Flow

```mermaid
flowchart LR
    A[Input] --> B[InputValidation]
    B --> C[PromptInjection]
    C --> D[Jailbreak]
    D --> E[PII Redaction]
    E --> F[Agent]
    F --> G[OutputValidation]
    G --> H[Moderation]
    H --> I[Hallucination]
    I --> J[Final PolicyResult]
```

## Deterministic vs LLM Guardrails

Deterministic guardrails use regex, keywords, heuristics, and token-like patterns. They are fast, cheap, auditable, and good for PII, known jailbreak phrases, unsafe instruction patterns, profanity, and schema validation.

LLM guardrails use contextual reasoning through `LLMDetector`. They are better for nuanced bias, toxicity, jailbreak intent, hallucination risk, and semantic policy violations. They should be cached, batched, monitored, and treated as probabilistic signals rather than absolute truth.

## Security Architecture

Security checks are layered. Prompt injection and jailbreak detection run at input time. PII detection runs on both input and output and can redact sensitive values. Hallucination detection runs on output and supports retrieval context and citation hooks for RAG, MCP, and LLM-only systems.

## Ethical Guardrails

The ethical layer includes toxicity, bias, fairness, and moderation. These guardrails produce severity-scored findings so product teams can choose whether to warn, redact, block, or escalate.

## Hallucination Mitigation

The hallucination guardrail checks unsupported claims against retrieval context, flags overconfident claims when no grounding exists, validates citation hooks, and optionally delegates nuanced scoring to an LLM detector.

## Reusable Design

The framework uses middleware, strategy, adapter, policy engine, plugin, and dependency injection patterns:

- Middleware: `GuardrailPipeline` processes text before and after the agent.
- Strategy: regex, heuristic, LLM, and embedding detectors are interchangeable.
- Adapter: `LLMDetector` accepts any chat-style client.
- Policy engine: `PolicyManager` converts many findings into one decision.
- Plugin architecture: new guardrails subclass `BaseGuardrail` and can be added with `engine.add_guardrail(...)`.
- Dependency injection: settings, telemetry, metrics, LLM clients, and guardrail lists can be supplied by callers.

## Production-Readiness Review

This implementation is production-style, but teams should still add durable audit logs, per-tenant configuration, real moderation providers, real embedding providers, rate limits, policy versioning, red-team prompt suites, and human review workflows before high-risk deployment.
