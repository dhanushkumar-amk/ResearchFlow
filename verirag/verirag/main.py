import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .documents import MAX_BYTES, extract, split
from .graph import build_graph
from .models import Embeddings, ModelError
from .retrieval import Retriever
from .store import Store

STATIC = Path(__file__).with_name("static")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1800)
    strategy: str = Field(default="hybrid", pattern="^(dense|hybrid|rerank)$")


def create_app(path: Path | None = None):
    store = Store(path or Path(os.getenv("VERIRAG_DB", "data/verirag.sqlite3")))
    embeddings = Embeddings()
    retriever = Retriever(store, embeddings)
    graph = build_graph(retriever)
    app = FastAPI(title="VeriRAG")
    app.mount("/assets", StaticFiles(directory=STATIC), name="assets")

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/documents")
    def documents():
        return store.documents()

    @app.post("/api/documents", status_code=201)
    def upload(file: UploadFile):
        name = Path(file.filename or "").name
        try:
            data = file.file.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise HTTPException(413, "Files must be 10 MB or smaller.")
            try:
                parts = split(extract(name, data))
            except ValueError as error:
                raise HTTPException(422, str(error)) from None
            except Exception:
                raise HTTPException(422, "The file could not be read.") from None
            try:
                vectors = embeddings.encode([text for _, text in parts])
            except ModelError as error:
                raise HTTPException(502, str(error)) from None
            return store.add(name, parts, vectors, embeddings.identity)
        finally:
            file.file.close()

    @app.delete("/api/documents/{identifier}", status_code=204)
    def delete(identifier: str):
        if not store.delete(identifier):
            raise HTTPException(404, "Document not found.")

    @app.post("/api/ask")
    def ask(request: Question):
        question = request.question.strip()
        if not question:
            raise HTTPException(422, "Enter a question.")
        if request.strategy == "rerank" and not retriever.reranker_name:
            raise HTTPException(422, "Cross-encoder reranking is not configured.")
        try:
            result = graph.invoke({
                "question": question, "search_query": question,
                "strategy": request.strategy, "attempt": 0, "trace": [],
            })
        except ModelError as error:
            raise HTTPException(502, str(error)) from None
        excerpts = result["excerpts"]
        return {"answer": "\n\n".join(item["quote"] for item in excerpts) if excerpts else
                "No supporting excerpt was found in the indexed documents.",
                "excerpts": excerpts, "mode": result["mode"], "trace": result["trace"]}

    return app
