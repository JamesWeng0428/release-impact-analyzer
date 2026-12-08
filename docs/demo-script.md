# Garmin Connect App Release Impact Analyzer · 录屏讲稿

全程约 6–7 分钟，时间点供排练参考。**中文是给你的提示，引用框里的英文可以直接照读。** 命令可以逐条粘贴后按回车。出结果后停一拍，把鼠标移到要讲的那一行，再往下说。

## 开录前准备

把浏览器和终端放在要录的同一块屏幕，讲稿放在手机或另一块屏幕。提前打开下面两个浏览器标签页。

- **标签页 A** 打开 [GitHub 仓库](https://github.com/JamesWeng0428/release-impact-analyzer#readme)，让 README 的项目标题出现在画面中。
- **标签页 B** 打开 [Final report 第 2 节的系统图](https://github.com/JamesWeng0428/release-impact-analyzer/blob/main/docs/final-report.md#2-data-and-system-design)，把 `App Store reviews` 开头的图放在屏幕中央。

在你这台 Mac 的终端运行下面这段。看到 `Search engine ready` 和 `1435` 就准备好了。录制全程沿用这个终端和现有数据，调大字号，切回标签页 A，再开始录。

```bash
cd ~/CS410/release-impact-analyzer
export PATH="/opt/anaconda3/bin:$PATH"
export PYTHONPATH="$PWD/build-py"
python3 -c 'import ria; print("Search engine ready")'
wc -l data/appstore_reviews.jsonl
```

**读音**　`BM25` 读作 *bee em twenty-five*，`NDCG@10` 读作 *N-D-C-G at ten*，`5.21.1` 读作 *five point twenty-one point one*。

## 1. 开场 · 0:00–0:30

**屏幕** 停在标签页 A 的项目标题。这里不用敲命令。

> Hi, I’m James. For my CS410 project, I built a tool to search Garmin Connect reviews and compare app versions.
>
> Say I update the app and the next morning my watch won’t sync. I’d want to know two things. Is anyone else seeing this? And did people start mentioning it more often after this update?

## 2. 用一张图讲清楚工具怎么工作 · 0:30–1:05

**屏幕** 切到标签页 B。先指 `C++ index` 这一行，再指下面的 `version comparisons`。不用敲命令。

> I collected about fourteen hundred App Store reviews. The top line is the search part. My C plus plus index keeps track of which reviews contain each word. BM25 uses that index to rank the matches when I search for a symptom.
>
> The next line shows how Python builds the release report. It groups reviews by app version and counts connection complaints in each group.

## 3. 找到一条真实的同步投诉 · 1:05–1:50

**屏幕** 切到终端。先说这句，再运行命令。

> Let’s try one version, five point twenty-one point one. I’ll search for “sync” and ask for the top two results so we can read them.

```bash
python3 -m retrieval.search "sync" --version 5.21.1 --top-k 2
```

**出结果后** 指第一条 `I can’t sync my Garmin Watch`，再指它下面的 `app=5.21.1` 和评论正文。

> Look at the first one. This person says their watch stopped syncing with their phone after an update. Right above their comment, I can see the app version, the date, and the one-star rating.
>
> That gives me one example. Now I want to know how common that complaint was across the whole release.

## 4. 生成报告，查看投诉比例，再读回原评论 · 1:50–3:25

**屏幕和命令** 留在终端。第一行把报告存成 Markdown，成功时终端没有输出。第二行把要讲的四行显示出来。

```bash
python3 -m analysis.report --output build-py/demo-impact-report.md
grep -F -A 3 'Regression 5.21.1:' build-py/demo-impact-report.md
```

**指屏顺序** 先指 `63/87 complaints (72.4%)`，然后指下一行最右边的 `13.4%`。

> For this report, the tool went through all eighty-seven reviews for that version. It flagged sixty-three for connection problems. That’s about seventy-two percent.
>
> The next line gives me something to compare it with. Across those three earlier versions, about thirteen percent of reviews were flagged. Connection problems came up much more often in reviews for this release.

**接着指** 最后一行 `5.21.2` 的 `56.6%` 和 `no_clear_improvement`。

> Now look at the very next version. The rate comes down to about fifty-seven percent. The last column still says “no clear improvement.” With this sample, I’d want more evidence before saying the issue was fixed.

**再敲一行**，让报告里的第一条原始评论出现在屏幕上。指最后的 `cannot pair them again`。

```bash
grep -F -A 2 '### App 5.21.1 (eligible)' build-py/demo-impact-report.md
```

> Here’s one of the reviews behind that number. This person says all their devices got unpaired after the update, and they couldn’t pair them again. That gives me a specific problem I could try to investigate.

## 5. 用同一个查询演示 BM25 和 query expansion · 3:25–4:40

**屏幕** 留在终端。先试普通 BM25。

> Let me try a different symptom. Say the app crashes a few seconds after I open it. I’ll search for “app crash startup.”

```bash
python3 -m retrieval.search "app crash startup" --system bm25 --top-k 2
```

**出结果后** 指第 2 条 `920xt review` 里的 `doesn't crash`。把这两个词稍微读慢一点。

> See the second hit? It’s a five-star review. The person actually says the app *doesn’t crash*. BM25 picked up the word “crash,” even though the sentence means the opposite of what I was looking for.

**接着输入** 同一个查询，只改 `--system`。新结果出来后，指第 2 条 `App crashes after 5 10 seconds`。

```bash
python3 -m retrieval.search "app crash startup" --system bm25_expanded --top-k 2
```

> I kept the same search and turned on query expansion. That adds forms like “crashes” and “crashing.” The first hit says the app crashes a lot. The second one says it keeps crashing after five to ten seconds. That one actually tells me *when* it happens.

## 6. 当场跑 Cranfield 自动评估 · 4:40–5:50

**屏幕** 留在终端。先讲为什么用这个数据集，再运行命令。

> That was one search. I also wanted to check how the ranking holds up across a lot of queries. I used Cranfield, a collection of papers about aircraft. It already has questions and judgments about which papers are relevant.
>
> This command runs the same two hundred twenty-five queries through plain BM25 and a baseline that just counts matching words.

```bash
python3 -m evaluation.cranfield
```

**出结果后** 先指右边 `P@10` 的 `0.1276` 和 `0.2160`，再指中间 `NDCG@10` 的 `0.1978` 和 `0.3344`。让表格留在屏幕上。

> The right column is precision at ten. With keyword search, a little over one of the first ten papers is relevant on average. With BM25, it’s a little over two.
>
> The middle column is N-D-C-G at ten. It gives more credit when a strong match comes up near the top. The score goes from just under point two to about point three three. So on Cranfield, BM25 puts useful papers closer to the top.

## 7. 给 grader 一个自己能跑的例子，收尾 · 5:50–6:25

**屏幕和命令** 在终端运行这一行。屏幕上会出现 `Sync failed`。说清楚这是仓库自带的示例。

```bash
python3 -m retrieval.search "sync" --reviews examples/retrieval_reviews.jsonl
```

> If you want to try this yourself, the repo comes with six made-up reviews. Here I’ve pointed the same search command at that sample, and it finds this “Sync failed” review. You can run the full Cranfield benchmark from the repo too.

**最后一个画面** 切回标签页 A，定位到 README 的 **Build and test**。说完停一拍，再结束录制。

> The setup is right here in the README. What I like about the Garmin example is that when I see a jump in complaints, I can go straight back to what people wrote about their watches. Thanks for watching.

---

## 备用 · 在只有 GitHub 文件的电脑上演示

上面是你在本机录制的完整路线。换到新电脑时，先按 [README 的构建说明](../README.md#build-and-test) 构建 Python 模块，在同一个 Python 环境、仓库根目录运行下面的命令。用这段替换第 3–5 幕，接回第 6 幕的 Cranfield，第 7 幕直接切到 README 收尾。

```bash
export PYTHONPATH="$PWD/build-py"
python3 -m retrieval.search "sync" --reviews examples/retrieval_reviews.jsonl
python3 -m retrieval.search "sync" --reviews examples/retrieval_reviews.jsonl --version 5.21.1 --system bm25_expanded
python3 -m analysis.report --reviews examples/retrieval_reviews.jsonl --output build-py/demo-sample-report.md
grep -F 'Insufficient comparable versions' build-py/demo-sample-report.md
```

**屏幕** 逐条运行。第一次搜索指 `Sync failed`，第二次指新增的 `Syncing broken`，最后指报告里的 `Insufficient comparable versions`。

> These are the six sample reviews from the repo. The first search finds “Sync failed.” With expansion on, it also finds “Syncing broken” on the same app version. The sample is too small to compare releases, and the report tells me that here. I’ll switch to Cranfield for the full ranking test.
