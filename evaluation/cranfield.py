"""Run the project's keyword and BM25 rankers on the CS410 Cranfield collection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import ria

from evaluation.retrieval import ndcg_at, precision_at
from retrieval.search import keyword_ranking


COLLECTION = Path(__file__).with_name("cranfield.zip")


def evaluate(collection: Path = COLLECTION) -> dict:
    with ZipFile(collection) as archive:
        # Document IDs are zero-based line offsets, including the two empty records.
        documents = archive.read("cranfield.dat").decode("utf-8").splitlines()
        queries = archive.read("cranfield-queries.txt").decode("utf-8").splitlines()
        qrels = archive.read("cranfield-qrels.txt").decode("utf-8").splitlines()

    judgments: dict[int, dict[str, int]] = {q: {} for q in range(1, len(queries) + 1)}
    for row in qrels:
        query_id, doc_id, grade = map(int, row.split())
        if query_id not in judgments or not 0 <= doc_id < len(documents) or grade not in range(1, 5):
            raise ValueError(f"Invalid Cranfield judgment: {row}")
        if str(doc_id) in judgments[query_id]:
            raise ValueError(f"Duplicate Cranfield judgment: {row}")
        judgments[query_id][str(doc_id)] = grade
    if not queries or not all(judgments.values()):
        raise ValueError("Every Cranfield query needs relevance judgments")

    index = ria.InvertedIndex()
    term_sets = []
    for text in documents:
        index.add_document(text)
        term_sets.append(set(ria.tokenize(text)))

    per_query = []
    for qid, query in enumerate(queries, start=1):
        rankings = {
            "keyword": [str(doc) for doc, _ in keyword_ranking(query, term_sets)[:10]],
            "bm25": [str(hit.doc) for hit in ria.bm25_search(index, query, 10)],
        }
        scores = {}
        for system, ranked in rankings.items():
            # Unjudged hits score zero. Keep all known judgments for the ideal DCG.
            labels = dict.fromkeys(ranked, 0) | judgments[qid]
            scores[system] = {
                "ndcg@10": ndcg_at(ranked, labels, k=10, linear_gain=True),
                "precision@10": precision_at(ranked, labels, k=10),
            }
        per_query.append({"query_id": qid, "scores": scores})

    metrics = {
        system: {metric: mean(row["scores"][system][metric] for row in per_query)
                 for metric in ("ndcg@10", "precision@10")}
        for system in ("keyword", "bm25")
    }
    return {"documents": len(documents), "queries": len(queries),
            "judgments": len(qrels), "metrics": metrics, "per_query": per_query}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Include metrics for every query")
    args = parser.parse_args()
    report = evaluate()
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
        return
    print(f"Cranfield: {report['documents']} documents, {report['queries']} queries, "
          f"{report['judgments']} supplied judgments")
    print(f"{'Method':<12} {'NDCG@10':>8} {'P@10':>8}")
    for system, metrics in report["metrics"].items():
        print(f"{system:<12} {metrics['ndcg@10']:>8.4f} {metrics['precision@10']:>8.4f}")


if __name__ == "__main__":
    main()
