# process-safety-rag

A retrieval-augmented generation (RAG) assistant over public investigation reports from the US Chemical Safety Board (CSB). Built in public, one module at a time.

> **Status:** early work in progress. Today the repo has the project skeleton, a first call to the Claude API, and a test setup. Retrieval, citations, evals and deployment are planned but not built yet.

## Why

Process safety lessons are buried in long PDF reports. The goal is an assistant that answers questions about past incidents and cites the exact report passage behind each answer, and that refuses to answer when the evidence is missing.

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

Tests marked `integration` call the real API and cost money. Run them on purpose with:

```bash
uv run --env-file .env pytest -m integration
```

## Data

Reports come from the CSB public website. This project is **not affiliated with the CSB**. Usage terms for the data will be checked before ingestion.

## License

MIT
