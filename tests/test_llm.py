import pytest

from process_safety_rag.llm import ask


@pytest.mark.integration
def test_ask_returns_text():
    answer = ask("Say hi")
    assert isinstance(answer, str)
    assert answer
