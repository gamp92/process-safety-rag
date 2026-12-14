from process_safety_rag.ingest import Chunk
from process_safety_rag.retrieve import BM25Index, tokenize


def make_chunk(report_id: str, n: int, text: str) -> Chunk:
    return Chunk(f"{report_id}:p1:c{n}", report_id, report_id, 1, text, "u")


def test_tokenize_drops_stopwords_and_case():
    assert tokenize("The Blowdown drum, and a stack") == ["blowdown", "drum", "stack"]


def test_search_ranks_matching_chunk_first():
    index = BM25Index(
        [
            make_chunk("a", 0, "hydrogen sulfide release at a waterflood station"),
            make_chunk(
                "b",
                0,
                "isomerization unit raffinate splitter overfilled the blowdown drum",
            ),
            make_chunk("c", 0, "dust explosion in a sugar refinery"),
        ]
    )
    [(best, score), *_] = index.search("blowdown drum overfill")
    assert best.report_id == "b"
    assert score > 0


def test_search_returns_nothing_when_no_term_matches():
    index = BM25Index([make_chunk("a", 0, "dust explosion")])
    assert index.search("ammonia refrigeration") == []


def test_search_caps_chunks_per_report():
    chunks = [make_chunk("a", n, "furnace tube rupture") for n in range(5)]
    chunks.append(make_chunk("b", 0, "furnace explosion"))
    results = BM25Index(chunks).search("furnace", k=10, max_per_report=2)
    assert [c.report_id for c, _ in results].count("a") == 2
    assert any(c.report_id == "b" for c, _ in results)
