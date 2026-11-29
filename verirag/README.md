# VeriRAG

A Python document Q&A workspace. Upload knowledge sources, ask a question, and inspect the excerpts and citations the workflow returned.

## Run locally

Requires Python 3.11 or later. From the repository root:

```bash
cd verirag
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn verirag.main:create_app --factory
```

On Windows, activate with `.venv\Scripts\Activate.ps1`. Open <http://127.0.0.1:8000> for the workspace or <http://127.0.0.1:8000/docs> for the API. This is a single-user local service. Keep it bound to localhost until authenticated, per-user isolation is added. SQLite persists the document catalog, chunks, and vectors in `data/verirag.sqlite3`. Set `VERIRAG_DB` to choose another database. Qdrant runs in local in-memory mode and rebuilds its index from SQLite as the corpus changes.

## Retrieval and evidence

1. Import PDF, DOCX, TXT, or Markdown. Extraction preserves PDF page numbers. Text is split into overlapping passages at paragraph or sentence boundaries where possible.
2. Search with dense Qdrant vectors or combine dense results with BM25 using Reciprocal Rank Fusion. An optional cross-encoder reranks hybrid candidates.
3. LangGraph selects excerpts and checks that every quotation occurs in the cited passage. If no excerpt passes, it retries once with keyword rewriting and hybrid retrieval, then reports insufficient evidence.
4. The workspace shows the source filename, PDF page where available, passage number, and retrieval trace. The excerpt check validates quotation integrity. Semantic relevance and completeness require separate evaluation.

The default uses a lightweight hashed-token vectorizer and deterministic extractive selection. Set `GEMINI_API_KEY` for Gemini semantic embeddings or `GROQ_API_KEY` for LLM-based evidence selection. Inputs sent to configured providers may include document excerpts or chunks. Optional model settings are `GEMINI_EMBEDDING_MODEL` and `GROQ_MODEL`. Use a new database or re-upload sources when switching embedding models. Vectors from a different model are excluded from search.

To enable reranking:

```bash
pip install -e '.[rerank]'
export VERIRAG_RERANK_MODEL=cross-encoder/ms-marco-MiniLM-L6-v2
```

Restart the service after setting the variable. For a locally trusted MCP client, install with `pip install -e '.[mcp]'` and run `python -m verirag.mcp_server` over stdio using the same database and model configuration. It exposes document search.

## Benchmark and tests

```bash
python -m pytest -q
python -m verirag.benchmark evaluation/sample.json --output /tmp/verirag-benchmark.json
# After enabling the optional cross-encoder:
python -m verirag.benchmark evaluation/sample.json --strategy dense --strategy hybrid --strategy rerank
```

The benchmark reports document Recall@5, cited reference coverage, expected-phrase hit rate, and measured p95 answer latency on the supplied labeled corpus. The four-question sample is for smoke testing. A portfolio benchmark should use a larger, independently labeled dataset before drawing quality or latency conclusions.

A local Docker build is available with `docker build -t verirag .` and `docker run --rm -p 127.0.0.1:8000:8000 -v verirag-data:/data verirag`.

## Scope

This Python app is the replacement workflow for document Q&A. The original ResearchFlow app and its report data are separate. Existing accounts, documents, and reports are not migrated automatically. Production multi-user hosting, conversational persistence, streaming, RAGAS, MLflow, and cloud deployment are follow-up work.
