"""Step through the Garmin search, release analysis, and Cranfield benchmark."""

import os
from pathlib import Path
import shutil
import sys
from textwrap import fill

from analysis.report import generate_report


CASE_VERSION = "5.21.1"
GARMIN_REVIEWS = Path("data/appstore_reviews.jsonl")
SAMPLE_REVIEWS = Path("examples/retrieval_reviews.jsonl")


def screen(title, source):
    if sys.stdout.isatty() and os.environ.get("TERM", "dumb") != "dumb":
        print("\033[2J\033[H", end="")
    print(f"Garmin Connect Release Impact Analyzer\n\n{title}\n{source}\n")


def pause(message):
    if sys.stdin.isatty():
        input(f"\nPress Enter {message}.")


def print_review(review, label=""):
    print(f"{label}{review['title']}")
    print(f"App {review['app_version']} | {review['date'][:10]} | {review['rating']}/5 stars")
    width = min(shutil.get_terminal_size().columns, 76)
    print(fill(" ".join(review["text"].split()), width=width))


def show_release_case(report):
    regression = next((row for row in report["recovery"]["regressions"]
                       if row["version"] == CASE_VERSION), None)
    if regression is None:
        if report["status"] == "insufficient_comparable_versions":
            print("Insufficient comparable versions to test for a regression.")
        else:
            print(f"No regression flagged for app {CASE_VERSION}.")
        return

    print(f"App {CASE_VERSION}  {regression['rate']:.1%} "
          f"({regression['complaints']}/{regression['reviews']} reviews flagged)")
    baseline = ", ".join(regression["baseline_versions"])
    print(f"Prior baseline  {regression['baseline_rate']:.1%} ({baseline})")

    follow_up = next((row for row in report["recovery"]["comparisons"]
                      if row["regression_version"] == CASE_VERSION), None)
    if follow_up is not None and follow_up["rate"] is not None:
        verdict = follow_up["verdict"].replace("_", " ")
        print(f"App {follow_up['version']}  {follow_up['rate']:.1%} ({verdict})")

    release = next(row for row in report["timeline"] if row["version"] == CASE_VERSION)
    evidence = next((review for review in release["evidence"] if review["kind"] == "complaint"), None)
    if evidence is not None:
        print("\nA review behind the spike")
        print_review(evidence)


def main():
    try:
        from retrieval.search import ReviewSearch, expand_query, load_documents
        from evaluation.cranfield import main as show_cranfield
    except ImportError:
        sys.exit("Could not load the search engine. See README → Build and test. "
                 "Use make demo PYTHON=/path/to/python if needed.")

    using_garmin = GARMIN_REVIEWS.is_file()
    reviews_path = GARMIN_REVIEWS if using_garmin else SAMPLE_REVIEWS
    reviews = load_documents(reviews_path)
    engine = ReviewSearch(reviews)
    corpus = "App Store reviews" if using_garmin else "bundled synthetic reviews"
    source = f"{len(reviews):,} {corpus}"

    screen("1/4  Find a sync complaint", source)
    print(f'Query "sync"  |  App {CASE_VERSION}  |  BM25\n')
    hits = engine.search("sync", k=1, version=CASE_VERSION)
    if hits:
        print_review(hits[0])
    else:
        print("No matching reviews.")
    pause("to compare releases")

    screen("2/4  Compare connectivity complaints", source)
    show_release_case(generate_report(reviews_path))
    pause("to compare search results")

    screen("3/4  Try query expansion", source)
    query = "app crash startup" if using_garmin else "sync"
    version = None if using_garmin else CASE_VERSION
    print(f'Query "{query}"')
    if version is not None:
        print(f"App {version}")
    print(f'Expanded query "{expand_query(query)}"\n')
    for system, label in (("bm25", "BM25"), ("bm25_expanded", "BM25 + query expansion")):
        results = engine.search(query, k=2, system=system, version=version)
        print(label)
        if len(results) >= 2:
            print_review(results[1], label="Rank 2  ")
        else:
            print("No second result.")
        print()
    pause("to run Cranfield")

    screen("4/4  Measure ranking quality", "Keyword overlap vs. BM25")
    show_cranfield()
    pause("to finish")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except (OSError, ValueError) as error:
        sys.exit(f"Demo could not continue: {error}")
