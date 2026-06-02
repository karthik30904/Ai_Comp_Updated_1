# guardrail-utils

Reusable AI guardrails middleware for chatbots, RAG systems, MCP agents, workflow agents, tool-calling agents, and multi-agent systems.

## Setup

```bash
uv sync
uv run pytest
```

Or install the package directly:

```bash
pip install -e packages/guardrail-utils
```

## Quick Start

```python
from guardrail_utils import GuardrailEngine

guardrail_engine = GuardrailEngine()

input_result = guardrail_engine.run_input_guardrails(user_input)
if not input_result.allowed:
    return input_result.final_text

llm_response = agent.run(input_result.final_text)
output_result = guardrail_engine.run_output_guardrails(llm_response)
return output_result.final_text
```

## Plug-In Usage

```python
guardrail_engine.disable("bias_detection")
guardrail_engine.enable("pii_detection")
agent.add_guardrail(guardrail_engine)
```

## Categories

- Technical: input validation, output validation, robustness checks, performance monitoring.
- Ethical: toxicity, bias, fairness, moderation.
- Security: prompt injection, jailbreaks, PII, hallucination risk.

## Chainlit Demo

```bash
uv run chainlit run app/ui/chainlit_guardrail_demo.py
```

## Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Input Guardrails]
    B -->|allow or redact| C[LLM or Agent]
    B -->|block| X[Blocked Response]
    C --> D[Output Guardrails]
    D -->|allow, warn, or redact| E[Final Response]
    D -->|block| Y[Blocked Response]
```
