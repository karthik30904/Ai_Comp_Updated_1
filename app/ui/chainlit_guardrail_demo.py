from __future__ import annotations

import chainlit as cl

from guardrail_utils import GuardrailEngine

engine = GuardrailEngine()


def _render_result(title: str, result) -> str:
    lines = [
        f"## {title}",
        f"- Allowed: `{result.allowed}`",
        f"- Action: `{result.action.value}`",
        f"- Severity: `{result.severity.value}`",
        f"- Triggered: `{', '.join(result.triggered_guardrails) or 'none'}`",
        f"- Final text: `{result.final_text}`",
    ]
    for item in result.results:
        if item.triggered:
            lines.extend([
                "",
                f"### {item.guardrail_name}",
                f"- Why: {item.reason}",
                f"- Action taken: `{item.action.value}`",
                f"- Severity: `{item.severity.value}`",
            ])
            for detection in item.detections:
                lines.append(f"- Detection `{detection.name}`: {detection.reason}")
    return "\n".join(lines)


@cl.on_chat_start
async def on_chat_start() -> None:
    await cl.Message(
        content=(
            "Guardrail demo ready. Send a normal prompt, PII, a jailbreak attempt, "
            "or a risky output-style claim to see the middleware decision."
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message) -> None:
    input_result = await engine.arun_input_guardrails(message.content)
    await cl.Message(content=_render_result("Input guardrails", input_result)).send()
    if not input_result.allowed:
        return

    demo_response = (
        "This is a demo agent response. According to studies, this is always guaranteed "
        "to work without exception."
    )
    output_result = await engine.arun_output_guardrails(
        demo_response,
        retrieval_context=["This demo has no authoritative study context."],
        citations=["source-1"],
    )
    await cl.Message(content=_render_result("Output guardrails", output_result)).send()
