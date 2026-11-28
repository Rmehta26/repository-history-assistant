# Testing

## Automated tests (pytest)

Run: `python -m pytest -q` (with coverage: `python -m pytest -q --cov=backend --cov=rag --cov=ingestion --cov=database`).

Result in the build environment on 2026-11-26: **49 passed** (Python 3.13 locally; CI uses 3.12).

| File | What it proves |
|---|---|
| `tests/test_rag_v2.py` | Intent routing; source-type filtering; BM25 index reused until the KB changes; LangChain retriever output; GitHub URLs with line anchors; citation checker; evidence packing (diversity + budget); LangGraph runs only the needed retrievers; no LLM call without evidence; answer cache; SSE event order and TTFT ≤ total; percentile maths |
| `tests/test_indexing_v2.py` | Python chunks with symbols and line ranges; markdown/config classification; file filters; commit chunks; **full → incremental on a real git repo**: modify / rename / delete handled, untouched files not re-embedded, only the changed function re-embedded; no-op update embeds nothing; full-index fallback |
| `tests/test_real_chroma.py` | Indexer + hybrid search against **real ChromaDB**, including the `$and`/`$in` delete filter |
| `tests/test_api_v2.py` | Health/readiness; register/login/refresh/me; `AUTH_REQUIRED` enforcement; login rate limit; `/api/chat`; v1 `/api/query` response shape; SSE streaming; feedback + latency metrics; webhook signature rejection, **duplicate delivery ignored**, branch/repo filtering, ping, issue/PR routing; CI webhook; missing secret → 503; KB status/reindex/commits; `/app` page |
| `tests/test_integrations_v2.py` | GitHub PR/issue documents with pagination and linked issues; rate-limit wait and retry; embedding batching and query cache; LLM provider switch, missing-key error and fallback; Redis cache round trip (fakeredis) |
| `tests/test_api.py`, `test_code_parser.py`, `test_hybrid_retriever.py` | v1 tests, still passing |

Tests never call real LLMs or GitHub. They use a fake chat model, a deterministic embedder and mocked HTTP transports, so CI is fast and free.

## Manual / end-to-end checks
- Browser: the `/app` dashboard was driven with Playwright against a running API (real ChromaDB, fake LLM). Ask → streamed answer → evidence panel → citation click; Latency, Knowledge base, Commits and Evaluation tabs; phone-width layout. **No console errors.**
- Benchmark scripts (`evaluation/latency_benchmark.py`, `run_eval_v2.py`) were smoke-tested against that server. Those runs used a fake model, so their outputs were discarded and are not reported.
- **Still to do on your machine:** run with real Ollama or a hosted model, run the Podman stack, build the Android app, and do the live deployment. Record the evidence in `docs/CHECKLIST.md`.

## AI-assisted test generation (Qodo / CodiumAI)
* `.github/workflows/test-gen.yml` runs **Qodo Cover** (`cover-agent`; CodiumAI is now Qodo; unmaintained since June 2025 but functional) on a chosen source file. It measures coverage before and after, and writes a results table (`scripts/coverage_summary.py`) to the run summary. Generated tests go to an `ai-tests/<run>` branch as a **draft PR**.
* `.github/workflows/ai-review.yml` runs **Qodo PR-Agent** (`pr-agent==0.50.0`), which posts a description and review comments.
* **Human review is required:** read each generated test, delete tests that only assert implementation details or have flaky timing, and keep the ones that check real behaviour.
* **Record your results here:**

| Run | Source file | Tests generated | Passed | Failed | Coverage before → after | Kept after review |
|---|---|---:|---:|---:|---|---:|
| pending | | | | | | |
