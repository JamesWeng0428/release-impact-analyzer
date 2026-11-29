# Demo script

Garmin Connect App Release Impact Analyzer | James Weng

Suggested length: about 6–8 minutes, including commands and pauses. This is a rehearsal target, not a confirmed course time limit. Read the quoted text aloud; the other text is a presentation cue.

## Before recording

Use the existing local dataset. Do not collect new reviews during the demo, because the results could change. Open the terminal, this script, and the final report. Increase the terminal font size.

On James's current Mac, the native module was built with the Anaconda Python interpreter. Start the recording environment with:

```bash
cd /Users/wengzhiheng/CS410/release-impact-analyzer
export PATH="/opt/anaconda3/bin:$PATH"
export PYTHONPATH=build-py
python3 --version
python3 -c "import ria; print('Native search module ready')"
```

On another computer, follow the [README build instructions](../README.md#build-and-test) instead. Use the same Python interpreter for building and importing the module. The first installation/build needs network access; the demo commands then run offline.

Prepare the real-data report before recording:

```bash
python3 -m analysis.report --reviews data/appstore_reviews.jsonl --releases data/app_releases.jsonl --output build-py/demo-impact-report.md
```

Open `build-py/demo-impact-report.md` in a Markdown preview. Find the **Recovery** section and the **App 5.21.1** review evidence in advance. Also open the test-results table in `docs/final-report.md` and the architecture diagram there. Keep these views ready to avoid scrolling through the full timeline on camera.

The main walkthrough below needs the existing local `data/` files. They are not included in a GitHub clone. A public offline alternative is provided at the end.

## 1. Introduce the problem — about 40 seconds

**Show:** Project title and README.

> Hi, I'm James. My project is the Garmin Connect App Release Impact Analyzer.
>
> When an app stops syncing with a watch, users often search reviews to see if other people have the same problem. It can be hard to find useful reviews and compare different app versions.
>
> This tool does two things. It searches reviews by a user's problem, and it checks how connectivity complaints change across app versions.

## 2. Explain the system — about 40 seconds

**Show:** The architecture diagram in the final report.

> The current dataset has 1,435 App Store reviews. Each review keeps its text, app version, date, country, and rating.
>
> The search engine uses C++ for the index and BM25 ranking. Python handles data collection, analysis, and evaluation.
>
> Search and release analysis are separate. Search finds related reviews. Release analysis uses all the reviews for each version to calculate complaint rates.

## 3. Search and query expansion — about 90 seconds

**Run:**

```bash
python3 -m retrieval.search "app crash startup" --system bm25 --top-k 3
```

> Here I am looking for reviews about the app crashing at startup. Each result includes the review text and its metadata, so I can check what the user actually reported.

**Run:**

```bash
python3 -m retrieval.search "app crash startup" --system bm25_expanded --top-k 3
```

> This version adds related word forms, such as “crashes” and “crashing.” The result order changes because more terms can match.
>
> Expansion helped this development query in the evaluation, but it does not help every query. A lexical match can still miss the meaning of a review. For example, saying an app does not crash is different from reporting a crash.

**Cue:** In plain BM25, point to “920xt review” at rank 2. Its author says the app *doesn't crash*. In the expanded results, rank 2 is “App crashes after 5 10 seconds.” Read its first line and explain why it fits the query better. The top expanded result, “Meh,” reports frequent crashes but gives no startup timing.

## 4. Filter by app version — about 40 seconds

**Run:**

```bash
python3 -m retrieval.search "sync" --version 5.21.1 --top-k 3
```

> I can also focus on one app version. This command shows sync-related reviews for version 5.21.1.
>
> The version shown here is the Garmin Connect app version. It is not the watch's firmware version. These results help me inspect the reports, but they do not prove what caused the problem.

## 5. Generate and explain the impact report — about 90 seconds

**Run:**

```bash
python3 -m analysis.report --reviews data/appstore_reviews.jsonl --releases data/app_releases.jsonl --output build-py/demo-impact-report.md
```

**Show:** The generated report header, then **Recovery**, then two reviews under **App 5.21.1**. The command writes a file; it does not print the report or open a browser automatically.

> This command creates a report with version trends, statistical comparisons, and example reviews. It also saves the settings and input hashes so the analysis can be checked later.
>
> For version 5.21.1, the complaint rule flags 63 out of 87 reviews, or about 72 percent. The earlier baseline is about 13 percent. The detector flags this increase as a regression.
>
> Some later versions have lower rates, but the evidence is not strong enough to claim recovery under the current settings. The tool keeps that uncertainty in the output.
>
> These are patterns in the collected reviews. They are not failure rates for all Garmin users, and they do not prove that an update caused or fixed a bug.

## 6. Run the Cranfield benchmark — about 70 seconds

```bash
python3 -m evaluation.cranfield
```

> How do I know whether BM25 ranks documents better than counting matching words? I used Cranfield because its queries already have relevance judgments. This command builds the index and runs both methods on the same 225 queries.
>
> Look at P at ten. Keyword search finds about 1.28 documents with a positive grade in the first ten results per query. BM25 finds about 2.16. It also improves NDCG at ten, from 0.198 to 0.334, which gives more credit when a strong match appears near the top.
>
> Those numbers describe the aeronautics collection. The Garmin example shows what a user can do with the engine when investigating a specific release.

**Cue** Point to the two rows in the terminal. A grader can run the same command after building the repository. The benchmark includes the documents, queries and judgments.

## 7. Close — about 30 seconds

> The main result is a working tool that connects review search with app-version analysis. It preserves the original evidence and reports uncertainty when the data is limited.
>
> One thing I would improve is complaint detection. A review can mention a connection problem and then say it was fixed. More reviews would also help with versions that have very small samples.
>
> The repository includes setup instructions, tests and the Cranfield benchmark shown here. Thank you.

## Public offline alternative

Use this route if the real corpus is unavailable, or to show what a grader can run after cloning and building. Replace the live search and report sections with these commands. Do not present the synthetic reviews as real Garmin data.

```bash
export PYTHONPATH=build-py
python3 -m retrieval.search "sync" --reviews examples/retrieval_reviews.jsonl --system bm25 --top-k 3
python3 -m retrieval.search "sync" --reviews examples/retrieval_reviews.jsonl --system bm25_expanded --version 5.21.1 --top-k 3
python3 -m analysis.report --reviews examples/retrieval_reviews.jsonl --output build-py/demo-sample-report.md
python3 -m evaluation.cranfield
```

**Say:**

> These six reviews are made-up examples included in the repository. They show how search, filtering, and report generation work offline.
>
> The sample report says there are too few comparable versions. That is the expected result for this small dataset. The real-data case study is described separately in my report.

The synthetic sample does not demonstrate a supported regression or recovery. The Cranfield command runs the full benchmark in either version of the demo.

## Quick rehearsal checklist

- Confirm the native-module import succeeds with the selected Python.
- Run each command once and check that the real-data counts still match the report.
- Have the generated report and metric table open before recording.
- Name Cranfield when showing ranking scores and Garmin when showing version trends.
- Record a complete practice run and check audio, text size, and total length.
- Check the course's required video length and submission format before uploading.

No video has been recorded or submitted by preparing this script.
