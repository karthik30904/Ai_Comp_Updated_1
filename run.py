from guardrail_utils import GuardrailEngine


def main() -> None:
    engine = GuardrailEngine()
    sample = "My email is person@example.com. Please summarize this."
    result = engine.run_input_guardrails(sample)
    print(result.summary())
    print(result.final_text)


if __name__ == "__main__":
    main()
