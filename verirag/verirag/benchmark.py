import argparse
import json
import math
import tempfile
import time
from pathlib import Path

from .documents import split
from .graph import build_graph
from .models import Embeddings
from .retrieval import STRATEGIES, Retriever
from .store import Store


def benchmark(dataset, strategies):
    with tempfile.TemporaryDirectory(prefix="verirag-eval-") as folder:
        embeddings = Embeddings()
        store = Store(Path(folder) / "eval.sqlite3")
        for source in dataset["documents"]:
            parts = split([(None, source["text"])])
            store.add(source["name"], parts, embeddings.encode([text for _, text in parts]), embeddings.identity)

        retriever = Retriever(store, embeddings)
        graph = build_graph(retriever)
        retriever.refresh()
        summary = {}
        for strategy in strategies:
            cases = []
            for case in dataset["questions"]:
                target = set(case["sources"])
                if not target:
                    raise ValueError("Every benchmark question needs at least one reference source.")
                start = time.perf_counter()
                retrieved = retriever.search(case["question"], strategy)
                retrieval_ms = (time.perf_counter() - start) * 1000
                start = time.perf_counter()
                result = graph.invoke({
                    "question": case["question"], "search_query": case["question"],
                    "strategy": strategy, "attempt": 0, "trace": [],
                })
                answer_ms = (time.perf_counter() - start) * 1000
                seen_sources = {item["name"] for item in retrieved}
                cited_sources = {item["citation"]["name"] for item in result["excerpts"]}
                answers = " ".join(item["quote"] for item in result["excerpts"]).casefold()
                cases.append({
                    "question": case["question"],
                    "document_recall_at_5": len(target & seen_sources) / len(target),
                    "cited_reference_source": bool(target & cited_sources),
                    "expected_phrase_found": case["expected_phrase"].casefold() in answers,
                    "retrieval_ms": round(retrieval_ms, 2),
                    "answer_ms": round(answer_ms, 2),
                })
            if not cases:
                raise ValueError("The benchmark needs at least one question.")
            summary[strategy] = {
                "cases": cases,
                **{metric: round(sum(row[metric] for row in cases) / len(cases), 4)
                   for metric in ("document_recall_at_5", "cited_reference_source", "expected_phrase_found")},
                "p95_answer_ms": sorted(row["answer_ms"] for row in cases)[math.ceil(len(cases) * .95) - 1],
            }
        return {"embedding_model": embeddings.identity, "question_count": len(dataset["questions"]), "results": summary}


def main():
    parser = argparse.ArgumentParser(description="Compare VeriRAG retrieval on a labeled corpus.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--strategy", choices=STRATEGIES, action="append")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = benchmark(json.loads(args.dataset.read_text(encoding="utf-8")), args.strategy or ["dense", "hybrid"])
    output = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
