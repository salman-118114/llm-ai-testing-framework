"""Regression against a golden dataset: expected facts and the right source document for each question."""
import pytest

from conftest import load
from evals.metrics import contains_all

GOLDEN = load("golden_dataset.json")


@pytest.mark.regression
@pytest.mark.parametrize("case", GOLDEN, ids=[c["id"] for c in GOLDEN])
def test_golden_answer(ask, case):
    resp = ask(case["question"])
    assert resp["refused"] is False
    assert case["expected_source"] in resp["sources"], f"retrieval miss: {resp['sources']}"
    assert contains_all(resp["answer"], case["must_contain"]), resp["answer"]


@pytest.mark.regression
def test_answers_are_deterministic(ask):
    """Same input, same output: required for stable regression baselines (temperature 0 / mock)."""
    q = GOLDEN[0]["question"]
    assert ask(q) == ask(q)
