"""Command line: `psr download`, `psr ingest`, `psr embed`, `psr brief "..."`, `psr eval`."""

import argparse
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="psr", description="Pre-HAZOP Incident Brief")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser(
        "download", help="download the report PDFs listed in data/reports.csv"
    )
    sub.add_parser("ingest", help="chunk the downloaded PDFs into data/processed/")
    sub.add_parser("embed", help="turn the chunks into vectors for semantic search")
    brief = sub.add_parser("brief", help="write a brief for a unit or change")
    brief.add_argument("description", help="the unit, equipment or change under review")
    brief.add_argument(
        "--out", type=Path, help="also save the brief to this Markdown file"
    )
    evals = sub.add_parser("eval", help="score retrieval against evals/golden.jsonl")
    evals.add_argument(
        "--retriever",
        choices=("bm25", "semantic", "hybrid"),
        default="bm25",
        help="which search to score",
    )
    evals.add_argument(
        "--k", type=int, default=12, help="chunks retrieved per question"
    )
    evals.add_argument(
        "--out", type=Path, help="also save the report to this Markdown file"
    )
    evals.add_argument(
        "--synonyms",
        action="store_true",
        help="expand terms with the groups in data/synonyms.csv",
    )
    args = parser.parse_args(argv)

    # Imports inside each branch: `psr download` should not need pypdf or the API key.
    from process_safety_rag.catalog import load_catalog

    if args.command == "download":
        from process_safety_rag.download import download_all

        failed = download_all(load_catalog())
        print(
            f"done, {len(failed)} failed" + (f": {', '.join(failed)}" if failed else "")
        )
    elif args.command == "ingest":
        from process_safety_rag.ingest import ingest

        reports = load_catalog()
        total, skipped = ingest(reports)
        print(
            f"wrote {total} chunks from {len(reports) - len(skipped)} of {len(reports)} reports"
        )
        if skipped:
            print(
                f"WARNING: {len(skipped)} reports skipped (missing or unreadable PDF): "
                + ", ".join(skipped)
            )
    elif args.command == "brief":
        from process_safety_rag.brief import generate_brief, to_markdown
        from process_safety_rag.ingest import CHUNKS_PATH, load_chunks
        from process_safety_rag.retrieve import BM25Index

        if not CHUNKS_PATH.exists():
            parser.exit(
                1, "No chunks yet: run `psr download` and `psr ingest` first.\n"
            )
        doc = to_markdown(
            args.description, generate_brief(args.description, BM25Index(load_chunks()))
        )
        print(doc)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(doc, encoding="utf-8")
    elif args.command == "embed":
        from process_safety_rag.embed import VECTORS_PATH, Embedder, build_vectors
        from process_safety_rag.ingest import CHUNKS_PATH, load_chunks

        if not CHUNKS_PATH.exists():
            parser.exit(
                1, "No chunks yet: run `psr download` and `psr ingest` first.\n"
            )
        chunks = load_chunks()
        print(f"embedding {len(chunks)} chunks, this takes several minutes...")
        build_vectors(chunks, Embedder())
        print(f"wrote {VECTORS_PATH}")
    elif args.command == "eval":
        from process_safety_rag.evaluate import evaluate, load_golden, to_markdown
        from process_safety_rag.ingest import CHUNKS_PATH, load_chunks
        from process_safety_rag.retrieve import BM25Index, Synonyms

        if not CHUNKS_PATH.exists():
            parser.exit(
                1, "No chunks yet: run `psr download` and `psr ingest` first.\n"
            )
        chunks = load_chunks()
        synonyms = Synonyms.load() if args.synonyms else None
        index = BM25Index(chunks, synonyms)
        if args.retriever != "bm25":
            from process_safety_rag.embed import (
                VECTORS_PATH,
                Embedder,
                VectorIndex,
                load_vectors,
            )
            from process_safety_rag.retrieve import HybridIndex

            if not VECTORS_PATH.exists():
                parser.exit(1, "No vectors yet: run `psr embed` first.\n")
            semantic = VectorIndex(chunks, load_vectors(chunks), Embedder())
            index = (
                semantic
                if args.retriever == "semantic"
                else HybridIndex([index, semantic])
            )
        results = evaluate(load_golden(), index, k=args.k)
        label = args.retriever + (" + synonyms" if args.synonyms else "")
        doc = to_markdown(results, args.k, label)
        print(doc)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(doc, encoding="utf-8")
