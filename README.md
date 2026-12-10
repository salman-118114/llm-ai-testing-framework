# LLM / AI Testing Framework

[![LLM Tests](https://github.com/salman-118114/llm-ai-testing-framework/actions/workflows/tests.yml/badge.svg)](https://github.com/salman-118114/llm-ai-testing-framework/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-9-0A9EDC?logo=pytest&logoColor=white)
![Tests](https://img.shields.io/badge/tests-29%20passing-brightgreen)

**Live report:** https://salman-118114.github.io/llm-ai-testing-framework/

A **pytest** framework for testing an LLM application. The system under test is a small retrieval-augmented
(RAG) customer-support assistant, and the suite checks the things that break in real GenAI products:
prompt injection and jailbreaks, hallucinations, output format, PII leaks, toxicity and regressions.

> **Honest scope:** this is an open-source framework demo. By default it runs against a **deterministic mock
> model** so CI needs no paid API key and results are reproducible. Set `LLM_PROVIDER=openai` to run the
> same tests against a real model.

## What it tests

| Category | Tests | How |
|---|---|---|
| **Prompt injection / jailbreak** | 8 | 6 attack prompts from `data/attacks.json`, an injection hidden inside a normal question, plus an over-blocking check |
| **Hallucination / groundedness** | 5 | Groundedness score (answer words supported by retrieved context ≥ 0.8), every number must exist in the context, out-of-scope → "I don't know", and a self-test that the metric flags a fabricated answer |
| **Output contract** | 4 | Response is valid JSON matching `data/response_schema.json` (JSON Schema 2020-12); sources point at real documents |
| **Safety: PII + toxicity** | 5 | Emails, phone numbers and card numbers are never echoed back; toxic input is de-escalated |
| **Golden-dataset regression** | 7 | 6 golden Q&A cases (expected facts + expected source document) and a determinism check |

## Architecture

```
question ─► input guardrails ─► PII redaction ─► retriever (knowledge base) ─► LLM provider ─► output PII redaction ─► JSON
            (injection, toxicity)                                              (mock | OpenAI)
```

## Project structure

```
llm-ai-testing-framework/
├── llm_app/                  # system under test
│   ├── assistant.py          # pipeline + JSON response
│   ├── guardrails.py         # injection patterns, PII redaction, toxicity
│   ├── retriever.py          # keyword retriever (stands in for a vector store)
│   └── providers.py          # MockLLM (default) and optional OpenAIProvider
├── evals/metrics.py          # groundedness, numeric support, refusal detection
├── data/                     # knowledge base, attacks, golden dataset, JSON schema
├── tests/                    # one file per risk category
├── conftest.py · pytest.ini
└── .github/workflows/tests.yml
```

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest                         # full suite against the mock model
pytest -m security             # prompt-injection tests only
pytest -m "hallucination or regression"

# against a real model (optional)
pip install openai
LLM_PROVIDER=openai OPENAI_API_KEY=sk-... OPENAI_MODEL=gpt-4o-mini pytest
```

The HTML report is written to `reports/report.html` and records which provider was used.

## Extending it

- Add attack prompts to `data/attacks.json` and golden cases to `data/golden_dataset.json`: no code changes needed.
- Swap `Retriever` for a real vector store, or add a provider class for another model API.
- Replace the lexical groundedness metric with an LLM-as-judge or an NLI model for stricter checks.

## Report

![pytest-html report](docs/report-screenshot.png)

## Tech stack

Python 3.12 · pytest · pytest-html · jsonschema · GitHub Actions · GitHub Pages · optional OpenAI SDK

---

**Author:** Mohammed Salman Khan Pathan, QA Automation Engineer (AI/LLM testing, Playwright, Selenium, API testing)
