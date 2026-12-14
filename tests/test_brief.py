from types import SimpleNamespace

from process_safety_rag.brief import (
    build_search_results,
    generate_brief,
    render,
    to_markdown,
)
from process_safety_rag.ingest import Chunk
from process_safety_rag.retrieve import BM25Index

CHUNK = Chunk(
    "bp:p5:c0", "bp", "BP Texas City", 5, "The blowdown drum overfilled.", "u#page=5"
)


def cite(title: str, source: str) -> SimpleNamespace:
    return SimpleNamespace(title=title, source=source)


def text(t: str, citations=None) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=t, citations=citations)


class FakeClient:
    """Stands in for anthropic.Anthropic: records the request, returns a canned answer."""

    def __init__(self, content):
        self.request = None
        self.messages = self
        self._content = content

    def create(self, **kwargs):
        self.request = kwargs
        return SimpleNamespace(stop_reason="end_turn", content=self._content)


def test_search_results_carry_page_and_enable_citations():
    [block] = build_search_results([CHUNK])
    assert block["type"] == "search_result"
    assert block["source"] == "u#page=5"
    assert "p. 5" in block["title"]
    assert block["citations"] == {"enabled": True}


def test_render_numbers_sources_by_first_citation_and_skips_thinking():
    content = [
        SimpleNamespace(type="thinking", thinking=""),
        text("Drum overfilled", [cite("BP, p. 5", "u#page=5")]),
        text(" and "),
        text(
            "vented to air",
            [cite("BP, p. 7", "u#page=7"), cite("BP, p. 5", "u#page=5")],
        ),
    ]
    markdown, sources = render(content)
    assert markdown == "Drum overfilled[1] and vented to air[2][1]"
    assert sources == ["BP, p. 5 - u#page=5", "BP, p. 7 - u#page=7"]


def test_generate_brief_sends_retrieved_passages_as_search_results():
    client = FakeClient([text("Similar incident", [cite("BP, p. 5", "u#page=5")])])
    brief = generate_brief("blowdown drum", BM25Index([CHUNK]), client=client)
    sent = client.request["messages"][0]["content"]
    assert sent[0]["type"] == "search_result"
    assert sent[-1]["type"] == "text"
    assert brief.sources == ["BP, p. 5 - u#page=5"]
    assert "## Sources" in to_markdown("blowdown drum", brief)


def test_generate_brief_does_not_call_the_model_without_evidence():
    client = FakeClient([])
    brief = generate_brief("ammonia refrigeration", BM25Index([CHUNK]), client=client)
    assert client.request is None
    assert brief.passages_sent == 0
