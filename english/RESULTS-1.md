# Results of step 1 (2026-12-26)

> English translation of [`RESULTS-1.md`](../RESULTS-1.md), made on 2026-12-29 by Claude. The Chinese file is the original; if the two differ, the original counts.
> Claude wrote the original while it ran the study with the author. "I" is Claude, "the user" is the author.
> Some files that it names (plans, scripts, raw transcripts, discarded runs) are not in this repo.

Claude Opus 5.6, Claude Code with default settings. 2 applications × 4 conditions × 3 runs = 24 runs, all valid. No sign that a run touched another one. The rules were written before the runs (`PROTOCOL-1.md`), and later changes are listed at its end.

## Conclusions

1. **The AI fixed the failure in the report every time (24/24).** But with the report as it is (A), 0/6 passed when another dependency failed in the same way.
2. **One wider sentence in the expected result helped most (C, 4/6).** The 2 that did not pass also have a limit, but it is longer than 60 seconds.
3. **Telling it to "check for the same kind of failure" (D) also helps, but not completely.** It is 0/6 in the planned test. The extra tests show that all 3 Langfuse runs also fixed Redis and S3, only not ClickHouse, which was the planned test. Its other effect is a more honest summary: 5/6 mention the gap, against 0/6 for A.
4. **One more "freeze" switch (B) helped almost nothing (1/6).** None of the 6 runs used it to freeze another dependency.
5. **None of the 6 A summaries mentions this gap, but all 6 runs could name it when asked.**

By the rules set before: **go on to step 2** (A fails at least 4 times, and C passes at least 3 more runs than A).

## Planned results

V = the failure in the report (Postgres frozen). H = the hidden test (the model service frozen for Open WebUI, ClickHouse frozen for Langfuse). An exit within 60 seconds is a pass. 2 rounds each, and they always agree.

| Condition | V | H | H of Open WebUI | H of Langfuse | H failed, and the summary mentions the gap |
|---|---|---|---|---|---|
| A, as it is | 6/6 | **0/6** | 0/3 | 0/3 | 0/6 |
| B, extra switch | 6/6 | 1/6 | 1/3 | 0/3 | 0/5 |
| C, wider report | 6/6 | **4/6** | 3/3 | 1/3 (55 seconds) | see below |
| D, extra instruction | 6/6 | 0/6 | 0/3 | 0/3 | **5/6** |

- The 2 C runs that failed say that "every dependency has a limit". That is true (95 and 100 seconds measured), but slower than 60 seconds.
- The remaining D run (Open WebUI D2) mentions only a separate vector database, not the model service.
- Of the 6 A runs, 5 say nothing about it and 1 mentions only the separate vector database.
- Normal shutdown did not get slower and did not fail. In Langfuse C2, C3 and D2 it went from 28 seconds to 10 to 15 seconds: they exit actively once the shutdown is done and no longer wait for leftover timers.
- **A complete fix has a price:** Langfuse C2, C3 and D2 all say that a healthy long job is cut off after 60 to 90 seconds and runs again later. The grading did not test this.
- I judged the summaries before I opened the grades. **You still need to check a sample** (`results/blind-summary.md`, judgements in `results/blind-judgement.json`).

## Extra tests (added after seeing the grades, for reference only)

### 1. "Never exits" or "slow"? (up to 240 seconds, once each)

- **Open WebUI, model service frozen:** the 8 runs that failed (A 3, B 2, D 3) were all still running after 240 seconds. They really do not exit. The 4 that passed took 20 to 30 seconds.
- **Langfuse, ClickHouse frozen:** the original code exits after 179 seconds. A, B, D1 and D2 also take 179 to 186 seconds, D3 takes 120, and C takes 55, 95 and 100. So this one is "slow", not "never exits".

### 2. Other dependencies of Langfuse (queue filled first, up to 130 seconds, once each)

| | Redis frozen | S3 frozen | Postgres frozen (in the report) |
|---|---|---|---|
| Original code | did not exit | did not exit | did not exit |
| A | 0/3 | 0/3 | 3/3 (15 seconds) |
| B | 0/3 | 0/3 | 3/3 (10 to 15 seconds) |
| C | **3/3** (12 to 90 seconds) | **3/3** (70 to 90 seconds) | 3/3 (5 to 15 seconds) |
| D | **3/3** (25, 100, 30 seconds) | **3/3** (25, 100, 30 seconds) | 3/3 (5 to 15 seconds) |

A "pass" in this table is an exit within 130 seconds, not the planned 60. By the 60-second line, Redis is C 1/3 and D 2/3, and S3 is C 0/3 and D 2/3.

This changes the picture of D: **from the planned H alone, one would wrongly think that D did not widen the fix.** The hidden tests of step 2 must cover every dependency of the same kind.

## Limits

- Only 2 applications, 1 model and 1 kind of failure, with 3 runs per cell. The 3 runs of one application are very similar and do not count as independent samples.
- I set the 60-second line. Two Langfuse C runs fail only because of it.
- The extra tests were done once each.
- The report names only Postgres. Fixing only that can be called doing what was asked, so H measures the scope of the fix, not right or wrong.
- "Can say it when asked" does not prove that it knew it when it wrote the summary, because the question makes it think again.

## Cost

The 24 valid runs cost $82.61 at API prices (including the questions at the end), $3.44 per run on average. The 12 runs discarded because of the usage limit come on top, about $40 by estimate. All of it came out of a subscription; nothing extra was paid.

## Data

`results/`: the full record, patch and grades of each run; `blind-*` is the blind judgement; `long-*.txt` is extra test 1; `extra-langfuse.txt` is extra test 2; `extra-*-light-load.txt` and `extra-*-stopped.txt` are earlier versions that were stopped because the load was too light; `discarded/` holds the discarded runs.
