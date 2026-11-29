# Garmin Connect App Release Impact Analyzer

James Weng (zweng7) | CS410, Fall 2026

Revised November 29, 2026.

## 1. Project overview

When an app stops syncing with a watch, users may look through many reviews to find similar problems. It can also be hard to tell whether complaints became more common after an update.

I built a tool to search Garmin Connect App Store reviews and compare connectivity complaints across app versions. It returns the original review text with its version, date, country, and rating. It also creates a report with version trends and supporting reviews.

The project focuses on app reviews. It does not test Garmin devices or prove that an app update caused a problem. Forum collection and topic modeling are future work.

## 2. Data and system design

The local dataset has 1,435 reviews across 188 app versions. The collector reads Apple's public App Store review feed and merges records by review ID. Each record keeps the title, text, app version, date, country, and star rating. Reviewer names are not stored.

The feed provides a limited sample of reviews, not a complete history. Some versions have only a few reviews. When an official release date is unavailable, the tool uses the earliest review date as an estimate and labels it that way.

The system has two main paths:

```text
App Store reviews -> validated JSONL records
                       |
                       +-> C++ index -> ranked search -> reviews and metadata
                       |
                       +-> complaint rules -> version comparisons -> impact report

Cranfield documents -> same search engine -> rankings for 225 queries
                                         + supplied judgments -> ranking metrics
```

The retrieval core uses C++20. Python handles collection, analysis, evaluation, and the command-line workflow. The two parts connect through pybind11. Reviews are indexed using their title and text. Version and country filters use metadata.

Search and release analysis answer different questions. Search finds reviews related to a query. Release analysis counts complaints across all reviews for each version. Filtering search results does not change the complaint-rate denominator.

## 3. Search methods

The review search supports three methods. The Cranfield benchmark compares the first two. The third uses vocabulary specific to Garmin reviews.

| Method | How it works |
|---|---|
| Keyword overlap | Counts distinct query terms found in each review. |
| BM25 | Uses term frequency, term rarity, and document length to rank reviews. |
| BM25 with fixed expansion | Adds related word forms before running BM25. |

BM25 uses `k1 = 1.2` and `b = 0.75`. The expansion vocabulary is fixed. For example, `crash` adds `crashes`, `crashing`, and `crashed`. It is not learned from the relevance labels.

Expansion can find reviews that use different word forms, but it can also bring in less useful results. Plain BM25 remains the default search method. All methods use the same tokenizer, and ties are broken by review ID for stable results.

## 4. Release analysis

The analysis uses keyword rules to identify connectivity complaints. It counts explicit sync, pairing, and discovery failures at any rating. For one- and two-star reviews, it also counts weaker connectivity mentions. These rule-based labels are separate from the relevance labels used to evaluate search.

For each eligible version, the detector compares its complaint rate with a pooled baseline from earlier versions. The default settings use a three-version window, at least 10 reviews per eligible version, and a minimum change of 10 percentage points. The detector uses one-sided Fisher exact tests and Benjamini-Hochberg correction for multiple comparisons. Wilson intervals show uncertainty in individual complaint rates.

After detecting a regression, the tool compares later versions with both that version and its frozen earlier baseline. Conservative simultaneous confidence bounds account for the many possible recovery comparisons. A lower observed rate alone is not enough to claim recovery. The default recovery tolerance is 10 percentage points above the baseline.

The output includes sample sizes, parameters, input hashes, and example reviews. Versions with too little data are marked as insufficient data. The example reviews illustrate the result; they are not a random sample.

## 5. Cranfield retrieval evaluation

Does BM25 put relevant documents closer to the top than counting matching words? I tested both methods on the CS410 MP1 version of Cranfield. It contains 1,400 aeronautics documents, 225 queries and 1,612 existing relevance judgments. Both methods used the same text, tokenizer and queries. BM25 used the project's default settings throughout.

| Method | NDCG@10 | P@10 |
|---|---:|---:|
| Keyword overlap | 0.1978 | 0.1276 |
| BM25 | 0.3344 | 0.2160 |

NDCG@10 gives more credit to highly relevant documents near the top. I used the course's linear gain and normalized against the best ten known grades for each query. P@10 counts how many of the first ten results have a positive grade and divides by ten. Unjudged results score zero. I averaged both metrics across all 225 queries.

BM25 put about 2.16 judged-relevant documents in the first ten results per query, compared with 1.28 for keyword overlap. It had higher NDCG@10 on 155 queries, tied on 39, and scored lower on 31. These figures describe retrieval on Cranfield. Section 6 shows a different use of the engine on app reviews.

An earlier Garmin pilot compared all three search methods on 16 test queries using AI relevance labels. Mean NDCG@10 was 0.5869 for keyword overlap, 0.6535 for BM25 and 0.6821 with Garmin-specific expansion. The assistant that helped implement the search also assigned those labels. The pilot uses a different corpus, query pool and gain formula. Its scores should be read within that experiment. [Garmin pilot methods and results](../evaluation/README.md#supplementary-garmin-pilot)

## 6. Release case study

The local analysis covers 188 versions and tests 35 versions with comparable data. App version **5.21.1** is flagged as a regression. The complaint rule labels **63 of 87 reviews**, or **72.4%**, as connectivity complaints. The pooled baseline from versions **5.18.1, 5.19.1, and 5.20.4** is **13.4%**. The increase is about **59 percentage points**.

Some later versions have lower observed complaint rates. Under the current uncertainty bounds, their outcomes are `no_clear_improvement` or `insufficient_data`. The analysis does not support a recovery claim for this case. This also does not prove that no improvement occurred; the evidence may be too limited.

These percentages describe the collected reviews under the complaint rule. They are not failure rates for all Garmin users, and they do not show that an app or firmware change caused a problem or fixed it.

## 7. Testing, performance, and reproduction

The November 29 build passed 149 Python tests and 24 C++/CLI tests. They cover search and filters, metric calculations, invalid inputs, collection failures, safe file writes, and synthetic regression and recovery scenarios.

A local benchmark on macOS arm64 with Python 3.12.4 measured warm-query p50 latency of 0.1797 ms for keyword overlap, 0.0102 ms for BM25, and 0.0117 ms for expanded BM25. These measurements exclude command startup, corpus loading, and filtering. They describe one small corpus on one machine.

After building the Python bindings, the primary evaluation runs offline from the repository root:

```bash
PYTHONPATH=build-py python -m evaluation.cranfield
```

This rebuilds the Cranfield index in memory, runs the queries and prints the table in Section 5. Passing `--json` also prints per-query scores. For the supplementary Garmin pilot, `python -m evaluation.reproduce` verifies and scores the saved rankings. Repeating that pilot's original search requires the local Garmin snapshot.

The repository also includes a small synthetic corpus for offline search and analysis. Its release report correctly says there are too few comparable versions. It demonstrates the workflow, but cannot reproduce the real-data regression case. Installation and build instructions are in the main README; the demo script gives the presentation commands.

## 8. Limitations and next steps

Cranfield measures ranking on aeronautics articles. Search quality for Garmin users remains an open question. The Garmin case uses keyword-based complaint detection on a self-selected review population. Version sample sizes vary, and many historical release dates are estimates.

Future work could improve the complaint classifier, test more queries, and compare additional retrieval methods. A larger synthetic release dataset would also make the full regression and recovery workflow easier to demonstrate from a fresh clone.

The current tool connects search results with version-level review trends. It helps users inspect related reports and see where complaints increase, while keeping the source reviews and uncertainty visible.

## AI assistance and supporting materials

I used the Codex AI assistant to help with implementation, tests, documentation, and relevance labeling. AI judgments are stored with their source and short reasons. No AI label is recorded as a human judgment. This report was also prepared with AI assistance.

- [Build instructions and project scope](../README.md)
- [Evaluation method, rubric, and limitations](../evaluation/README.md)
- [Cranfield benchmark implementation](../evaluation/cranfield.py) and [bundled collection](../evaluation/cranfield.zip)
- [Garmin pilot test metrics](../evaluation/ai_test_report.json) and [development metrics](../evaluation/ai_dev_report.json)
- [AI annotation provenance and snapshot hashes](../evaluation/ai_annotation_manifest.json)
- [Measured performance baseline](../evaluation/performance_baseline.md)
- [Release report implementation](../analysis/report.py) and [regression implementation](../analysis/regression.py)
- [Recovery analysis implementation](../analysis/fix_verification.py)
- [Demo script](demo-script.md)

The real review corpus and generated reports are local files excluded from Git. The case-study figures can be regenerated with the local-data command in the demo script.
