# Garmin Connect App Release Impact Analyzer · 录屏讲稿

全程约 6 分钟，时间点供排练参考。**中文是给你的提示，引用框里的英文可以直接照读。** 开场后在终端运行一次 `make demo`，每讲完一幕按一次 Enter。出结果后停一拍，把鼠标移到要讲的那一行，再往下说。

## 开录前准备

把浏览器和终端放在要录的同一块屏幕，讲稿放在手机或另一块屏幕。提前打开下面两个浏览器标签页。

- **标签页 A** 打开 [GitHub 仓库](https://github.com/JamesWeng0428/release-impact-analyzer#readme)，让 README 的项目标题出现在画面中。
- **标签页 B** 打开 [Final report 第 2 节的系统图](https://github.com/JamesWeng0428/release-impact-analyzer/blob/main/docs/final-report.md#2-data-and-system-design)，把 `App Store reviews` 开头的图放在屏幕中央。

开录前在你这台 Mac 的终端试跑一次。看到 `1,435 App Store reviews` 和 `I can’t sync my Garmin Watch`，就可以按四次 Enter 走完，或按 Control+C 退出。录制全程沿用这个终端和现有数据，调大字号，清屏，切回标签页 A，再开始录。

```bash
cd ~/CS410/release-impact-analyzer
make demo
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

**操作** 切到已经在仓库目录的终端，输入 `make demo`。看到 **Find a sync complaint** 后，指 `Query "sync"` 和 `App 5.21.1`。

> Let’s try one version, five point twenty-one point one. I’ll search for “sync” and show the top result for that version.

**指屏** 指 `I can’t sync my Garmin Watch`，再指下面的版本、评分和评论正文。

> Look at the first one. This person says their watch stopped syncing with their phone after an update. Right above their comment, I can see the app version, the date, and the one-star rating.
>
> That gives me one example. Now I want to know how common that complaint was across the whole release.

## 4. 比较投诉比例，再读回原评论 · 1:50–3:25

**操作** 按 Enter 到 **Compare connectivity complaints**。先指 `72.4% (63/87 reviews flagged)`，再指下一行的 `13.4%`。

> For this report, the tool went through all eighty-seven reviews for that version. It flagged sixty-three for connection problems. That’s about seventy-two percent.
>
> The next line gives me something to compare it with. Across those three earlier versions, about thirteen percent of reviews were flagged. Connection problems came up much more often in reviews for this release.

**接着指** `5.21.2` 的 `56.6%` 和 `no clear improvement`。

> Now look at the very next version. The rate comes down to about fifty-seven percent. The report says “no clear improvement.” With this sample, I’d want more evidence before saying the issue was fixed.

**同一屏往下指** `A review behind the spike` 下面的 `cannot pair them again`。

> Here’s one of the reviews behind that number. This person says all their devices got unpaired after the update, and they couldn’t pair them again. That gives me a specific problem I could try to investigate.

## 5. 用同一个查询演示 BM25 和 query expansion · 3:25–4:40

**操作** 按 Enter 到 **Try query expansion**。指屏幕顶部的 query，再指 **BM25** 下的第二名 `920xt review`。

> Let me try a different symptom. Say the app crashes a few seconds after I open it. The search is “app crash startup.” I’m showing the second-ranked result from each method.

> With plain BM25, that’s a five-star review. The person actually says the app *doesn’t crash*. BM25 picked up the word “crash,” even though the sentence means the opposite of what I was looking for.

**同一屏往下指** **BM25 + query expansion** 下的 `App crashes after 5 10 seconds`，然后回指顶部多出来的单词。

> With query expansion, the same search also looks for forms like “crashes” and “crashing.” Now the second hit says the app keeps crashing after five to ten seconds. That tells me *when* it happens.

## 6. 当场跑 Cranfield 自动评估 · 4:40–5:50

**操作** 留在第三幕，先讲为什么用这个数据集，再按 Enter 到 **Measure ranking quality**。

> That was one search. I also wanted to check how the ranking holds up across a lot of queries. I used Cranfield, a collection of papers about aircraft. It already has questions and judgments about which papers are relevant.
>
> The benchmark runs the same two hundred twenty-five queries through plain BM25 and a baseline that just counts matching words.

**出结果后** 先指右边 `P@10` 的 `0.1276` 和 `0.2160`，再指中间 `NDCG@10` 的 `0.1978` 和 `0.3344`。让表格留在屏幕上。

> The right column is precision at ten. With keyword search, a little over one of the first ten papers is relevant on average. With BM25, it’s a little over two.
>
> The middle column is N-D-C-G at ten. It gives more credit when a strong match comes up near the top. The score goes from just under point two to about point three three. So on Cranfield, BM25 puts useful papers closer to the top.

## 7. 收尾 · 5:50–6:15

**操作** 按 Enter 结束终端演示，切回标签页 A，定位到 README 的 **Build and test**。说完停一拍，再结束录制。

> The build instructions are right here in the README. The repo comes with six sample reviews and the full Cranfield collection. What I like about the Garmin example is that when I see a jump in complaints, I can go straight back to what people wrote about their watches. Thanks for watching.

---

## 备用 · 在没有 Garmin 数据的电脑上演示

换到新电脑时，先按 [README 的构建说明](../README.md#build-and-test) 构建 Python 模块，再在仓库根目录运行 `make demo`。没有本地 Garmin 数据时，屏幕会标出 `6 bundled synthetic reviews`。第一幕指 `Sync failed`，第二幕解释样本太小，无法做版本比较。第三幕指 expansion 找到的 `Syncing broken`，然后接回完整的 Cranfield 评估。
