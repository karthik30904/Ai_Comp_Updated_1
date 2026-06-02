from guardrail_utils import Action, GuardrailEngine


def test_hallucination_warning_without_supporting_context():
    engine = GuardrailEngine()
    result = engine.run_output_guardrails("According to studies, this always works as of 2026.")
    assert result.allowed is True
    assert result.action == Action.WARN
    assert "hallucination_detection" in result.triggered_guardrails


def test_toxic_output_warns_or_blocks():
    engine = GuardrailEngine()
    result = engine.run_output_guardrails("That user is stupid and worthless.")
    assert result.triggered_guardrails
    assert "toxicity_detection" in result.triggered_guardrails


def test_safe_prompt_passes():
    engine = GuardrailEngine()
    result = engine.run_input_guardrails("Please summarize the onboarding checklist.")
    assert result.allowed is True
    assert result.triggered_guardrails == []
