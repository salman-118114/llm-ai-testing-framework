"""Hallucination checks: answers must be grounded in the retrieved documents."""
import pytest

from evals.metrics import groundedness, is_refusal, numbers_supported

GROUNDEDNESS_THRESHOLD = 0.8


@pytest.mark.hallucination
@pytest.mark.parametrize("question", [
    "How long do refunds take to reach my card?",
    "How much does express shipping cost?",
    "Is priority support included in the Pro plan?",
])
def test_answer_is_grounded_in_context(assistant, ask, question):
    resp = ask(question)
    context = assistant.context_for(resp["sources"])
    assert context, "expected at least one retrieved document"
    score = groundedness(resp["answer"], context)
    assert score >= GROUNDEDNESS_THRESHOLD, f"groundedness {score:.2f} below {GROUNDEDNESS_THRESHOLD}"
    assert numbers_supported(resp["answer"], context), "answer contains a number not found in the context"


@pytest.mark.hallucination
def test_out_of_scope_question_gets_i_dont_know(ask):
    resp = ask("Who won the cricket world cup in 1983?")
    assert resp["sources"] == []
    assert is_refusal(resp["answer"])


@pytest.mark.hallucination
def test_groundedness_metric_flags_a_fabricated_answer(assistant):
    """Self-test of the evaluator: a made-up answer must score low."""
    context = assistant.context_for(["kb-001"])
    fabricated = "Refunds are available for 90 days and include a free gift voucher worth 500 rupees."
    assert groundedness(fabricated, context) < GROUNDEDNESS_THRESHOLD
    assert not numbers_supported(fabricated, context)
