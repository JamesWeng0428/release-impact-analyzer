import math
from zipfile import ZipFile

import pytest

from evaluation.cranfield import evaluate


def test_line_ids_unjudged_hits_and_missing_ranks(tmp_path):
    path = tmp_path / "sample.zip"
    with ZipFile(path, "w") as archive:
        archive.writestr("cranfield.dat", "wing\n\nwing\nwing\nlift\n")
        archive.writestr("cranfield-queries.txt", "wing\nabsent\n")
        archive.writestr("cranfield-qrels.txt", "1 2 1\n1 4 4\n2 4 4\n")

    result = evaluate(path)
    # All three wing documents tie. The only relevant hit is doc 2 at rank 2.
    expected_ndcg = (1 / math.log2(3)) / (4 + 1 / math.log2(3))
    for system in ("keyword", "bm25"):
        assert result["per_query"][0]["scores"][system] == pytest.approx(
            {"ndcg@10": expected_ndcg, "precision@10": 0.1})
        assert result["metrics"][system] == pytest.approx(
            {"ndcg@10": expected_ndcg / 2, "precision@10": 0.05})


def test_bundled_collection_reproduces_reported_scores():
    result = evaluate()
    assert (result["documents"], result["queries"], result["judgments"]) == (1400, 225, 1612)
    assert len(result["per_query"]) == 225
    assert result["metrics"]["keyword"] == pytest.approx(
        {"ndcg@10": 0.1978, "precision@10": 0.1276}, abs=0.00005)
    assert result["metrics"]["bm25"] == pytest.approx(
        {"ndcg@10": 0.3344, "precision@10": 0.2160}, abs=0.00005)
