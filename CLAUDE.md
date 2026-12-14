# process-safety-rag

RAG assistant over public US Chemical Safety Board (CSB) investigation reports. Built in public as a learning project.

## Commands
- Install: `uv sync`
- Tests (free): `uv run pytest -m "not integration"`
- Integration tests (call the real API, cost money): `uv run --env-file .env pytest -m integration`
- Lint: `uv run ruff check`
- Format check: `uv run ruff format --check`
- Pipeline: `uv run psr download`, `uv run psr ingest`, `uv run --env-file .env psr brief "..."` (brief costs money)

## Layout
- `src/process_safety_rag/`: the package (importable code only).
- `tests/`: pytest tests, one file per module.
- `data/reports.csv`: the report manifest (committed). `data/raw/`: downloaded PDFs; `data/processed/`: chunks. Never committed.
- `docs/discovery.md`: the problem, user and metrics. Read it before changing scope.

## Conventions
- Python 3.13. Annotate arguments and return types of public functions.
- Keep module imports free of side effects; work happens inside functions.
- Commit messages: English, imperative, explain why.

## Rules
- Never read, print or commit `.env` or any API key.
- Run lint, format check and free tests before every commit.
- Do not call the real API from default tests; mark such tests `integration`.
- Before adding a dependency, say why and whether the standard library or an existing dependency already covers it.
