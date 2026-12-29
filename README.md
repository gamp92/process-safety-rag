# process-safety-rag

**Pre-HAZOP Incident Brief.** Describe a unit, piece of equipment or change; get a one-page brief of similar US Chemical Safety Board (CSB) incidents, their causes and failed safeguards, and questions for the HAZOP team. Every statement cites a CSB report and page.

> **Status:** week 1 of 3. End-to-end baseline works: 50 CSB reports, page-level chunks, BM25 keyword retrieval, and a brief written by Claude with API-level citations. Semantic and hybrid search are measured against BM25 in [evals/results/comparison.md](evals/results/comparison.md); the brief still uses BM25. Evals, guardrails and deployment come in weeks 2 and 3. Why this exists: [docs/discovery.md](docs/discovery.md).

## Why

OSHA's Process Safety Management rule asks every process hazard analysis to identify previous incidents with catastrophic potential ([29 CFR 1910.119(e)(3)(ii)](https://www.law.cornell.edu/cfr/text/29/1910.119)). The best public record of such incidents is the CSB's investigation reports, which are long PDFs. This tool puts them in front of the HAZOP team, with the page to check.

## How it works

```
data/reports.csv ──psr download──▶ data/raw/*.pdf ──psr ingest──▶ data/processed/chunks.jsonl
                                                                        │
"description of a unit or change" ──▶ BM25 top passages ──▶ Claude (search_result blocks, citations on) ──▶ brief with [n] → report, page
```

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

```bash
git clone https://github.com/gamp92/process-safety-rag.git
cd process-safety-rag
uv sync
cp .env.example .env
uv run pytest -m "not integration"
```

After copying, open `.env` and put your own key after `ANTHROPIC_API_KEY=`. `.env` is ignored by git; never commit it.

Build the corpus and write a brief (the brief calls the API; Claude Haiku 5.5 keeps it to cents):

```bash
uv run psr download    # ~50 PDFs from csb.gov into data/raw/ (skips files you already have)
uv run psr ingest      # page-aware chunks into data/processed/
uv run psr embed       # optional: local embeddings for semantic and hybrid search (several minutes)
uv run psr eval --retriever hybrid   # score bm25 (default), semantic or hybrid
uv run --env-file .env psr brief "Adding a bypass around the level control valve on a distillation column bottoms line" --out briefs/example.md
```

Tests marked `integration` call the real API and cost money. Run them on purpose with:

```bash
uv run --env-file .env pytest -m integration
```

## Data

Reports come from the [CSB website](https://www.csb.gov/investigations/completed-investigations/?Type=2). They are US federal government works, published free. `data/reports.csv` lists the 50 reports used, with links; the PDFs are downloaded locally and never committed. This project is **not affiliated with the CSB**.

## License

MIT
