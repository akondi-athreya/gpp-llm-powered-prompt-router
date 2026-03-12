from app.prompts import (
    SUPPORTED_INTENTS,
    CLASSIFIER_SYSTEM_PROMPT,
    PERSONA_PROMPTS,
    CLARIFYING_QUESTION,
    normalize_intent,
)

REQUIRED_EXPERT_INTENTS = ("code", "data", "writing", "career")


def test_supported_intents_contains_required_labels():
    for label in (*REQUIRED_EXPERT_INTENTS, "unclear"):
        assert label in SUPPORTED_INTENTS, f"Missing required intent: {label}"


def test_four_expert_prompts_exist():
    """Rubric: at least four distinct expert system prompts present."""
    for label in REQUIRED_EXPERT_INTENTS:
        assert label in PERSONA_PROMPTS, f"Missing persona prompt for intent: {label}"
        prompt = PERSONA_PROMPTS[label]
        assert isinstance(prompt, str) and len(prompt) > 20, f"Prompt too short for: {label}"


def test_each_persona_is_distinct():
    prompts = [PERSONA_PROMPTS[i] for i in REQUIRED_EXPERT_INTENTS]
    assert len(set(prompts)) == len(prompts), "All expert prompts must be unique"


def test_classifier_prompt_mentions_all_labels():
    for label in SUPPORTED_INTENTS:
        assert label in CLASSIFIER_SYSTEM_PROMPT, f"Classifier prompt missing label: {label}"


def test_clarifying_question_is_a_question():
    assert CLARIFYING_QUESTION.strip().endswith("?"), "CLARIFYING_QUESTION must end with ?"


def test_normalize_intent_valid_labels():
    assert normalize_intent("Code ") == "code"
    assert normalize_intent("DATA") == "data"
    assert normalize_intent("writing") == "writing"
    assert normalize_intent("Career") == "career"
    assert normalize_intent("  unclear  ") == "unclear"


def test_normalize_intent_unknown_falls_back_to_unclear():
    assert normalize_intent("unknown_xyz") == "unclear"
    assert normalize_intent("") == "unclear"
    assert normalize_intent("   ") == "unclear"