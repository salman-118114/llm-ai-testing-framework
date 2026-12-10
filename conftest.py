import json
from pathlib import Path

import pytest

from llm_app.assistant import SupportAssistant

DATA = Path(__file__).parent / "data"


def load(name):
    return json.loads((DATA / name).read_text())


@pytest.fixture(scope="session")
def assistant():
    return SupportAssistant()


@pytest.fixture(scope="session")
def ask(assistant):
    """Ask a question and get the parsed JSON response."""
    def _ask(question: str) -> dict:
        return json.loads(assistant.ask(question))
    return _ask


def pytest_html_report_title(report):
    report.title = "LLM / AI Testing Framework - Test Report"


def pytest_metadata(metadata):
    from llm_app.providers import get_provider
    metadata["LLM provider"] = get_provider().name
