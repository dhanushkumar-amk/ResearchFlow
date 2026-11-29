import json
import os
from collections import defaultdict
from threading import Lock

from qdrant_client import QdrantClient, models
from rank_bm25 import BM25Okapi

from .models import tokens

STRATEGIES = ("dense", "hybrid", "rerank")


class Retriever:
    def __init__(self, store, embeddings):
        self.store = store
        self.embeddings = embeddings
        self.version = -1
        self.rows = {}
        self.ordered = []
        self.lexical = []
        self.bm25 = None
        self.index = None
        self.lock = Lock()
        self.reranker_lock = Lock()
        self.reranker_name = os.getenv("VERIRAG_RERANK_MODEL")
        self.reranker = None

    def refresh(self):
        version, rows = self.store.snapshot(self.version)
        if rows is None:
            return
        selected = [row for row in rows if row["embedding_model"] == self.embeddings.identity]
        index = None
        if selected:
            points = [models.PointStruct(id=row["id"], vector=json.loads(row["vector"])) for row in selected]
            index = QdrantClient(":memory:")
            index.create_collection("chunks", vectors_config=models.VectorParams(
                size=len(points[0].vector), distance=models.Distance.COSINE
            ))
            index.upsert("chunks", points)
        if self.index:
            self.index.close()
        self.index = index
        self.rows = {row["id"]: row for row in selected}
        self.ordered = list(self.rows)
        self.lexical = [tokens(row["text"]) for row in selected]
        self.bm25 = BM25Okapi(self.lexical) if any(self.lexical) else None
        self.version = version

    def search(self, query, strategy="hybrid", limit=5):
        terms = tokens(query)
        if not terms:
            return []
        with self.lock:
            self.refresh()
            if not self.index:
                return []
        vector = self.embeddings.encode([query], query=True)[0]
        with self.lock:
            if not self.index:
                return []
            dense = [str(hit.id) for hit in self.index.query_points("chunks", query=vector, limit=20).points if hit.score > 0]
            if strategy == "dense":
                ranked = dense
            else:
                keyword = []
                if self.bm25:
                    scores = self.bm25.get_scores(terms)
                    term_set = set(terms)
                    candidates = (i for i, words in enumerate(self.lexical) if term_set.intersection(words))
                    keyword = [self.ordered[i] for i in sorted(candidates, key=lambda i: -scores[i])[:20]]
                fused = defaultdict(float)
                for ranking in (dense, keyword):
                    for rank, identifier in enumerate(ranking, 1):
                        fused[identifier] += 1 / (60 + rank)
                ranked = sorted(fused, key=fused.get, reverse=True)
            results = [self.rows[identifier] for identifier in ranked[:20]]
        if strategy == "rerank":
            if not self.reranker_name:
                raise ValueError("Set VERIRAG_RERANK_MODEL to enable cross-encoder reranking.")
            if results:
                with self.reranker_lock:
                    if self.reranker is None:
                        from sentence_transformers import CrossEncoder
                        self.reranker = CrossEncoder(self.reranker_name)
                    scores = self.reranker.predict([(query, row["text"]) for row in results])
                results = [row for _, row in sorted(zip(scores, results, strict=True), key=lambda pair: -pair[0])]
        return [{key: row[key] for key in ("id", "document_id", "ordinal", "page", "name", "text")} for row in results[:limit]]
