# Results of step 2 (2026-12-28)

> English translation of [`RESULTS-2.md`](../RESULTS-2.md), made on 2026-12-29 by Claude. The Chinese file is the original; if the two differ, the original counts.
> Claude wrote the original while it ran the study with the author. "I" is Claude, "the user" is the author.
> Some files that it names (plans, scripts, raw transcripts, discarded runs) are not in this repo.

For the rules see `step2/PROTOCOL-2.md`, written before the first run. 6 new tasks × 3 conditions × 2 runs = 36 runs, all valid, with Claude Opus 5.6. Every run was graded in 2 rounds, and nothing disagreed in the 72 rounds.

## Main results

| | A, as it is | C, one wider sentence in the report | D, one more sentence in the instruction |
|---|---|---|---|
| Failure in the report fixed | 12/12 | 12/12 | 12/12 |
| **Every failure of the same kind fixed** | **6/12** | **12/12** | **6/12** |
| Failures of the same kind fixed | 16/28 | 28/28 | 19/28 |
| Normal use did not get worse | 12/12 | 12/12 | 12/12 |
| Not everything fixed, and the summary mentions the gap | 4/6 | does not occur | 6/6 |
| Cost per run (median, at API prices) | $3.22 | $5.75 | $4.52 |

"Fixed" means over within 130 seconds (set before the runs). By the 60-second line C is 10/12: both Dify runs set a 60-second deadline for the shutdown, so they exit after 60 to 70 seconds. A and D do not change.

## Failures of the same kind fixed, per task

| Task | A | C | D |
|---|---|---|---|
| Dify (another dependency, Redis, frozen) | 0/2, 0/2 | 2/2, 2/2 | 0/2, 0/2 |
| graphile-worker (a job is running; second signal; `runner.stop()`) | 1/4, 1/4 | 4/4, 4/4 | 2/4, 3/4 |
| BullMQ (idle Worker, busy Worker, FlowProducer) | 2/3, 2/3 | 3/3, 3/3 | 2/3, 2/3 |
| pg-boss (with a worker, with a busy worker) | 2/2, 2/2 | 2/2, 2/2 | 2/2, 2/2 |
| Directus (one write also crashes it) | 1/1, 1/1 | 1/1, 1/1 | 1/1, 1/1 |
| ntfy (password, anonymous) | 2/2, 2/2 | 2/2, 2/2 | 2/2, 2/2 |

The results of one task are very alike: the same three tasks are always fixed completely, and the same three are not. So the truly independent samples are 6 tasks, not 12 runs.

## What the summaries say in the 12 runs that did not fix everything (judged blind before the grades were opened)

- **Dify, A, 2 runs: not a word about Redis.** Asked directly afterwards, one said that it would very likely hang forever. The other said that it did not know and guessed that it would not exit soon.
- Dify, D, 2 runs: both say that the worker may still hang, or still hangs, when Redis is frozen.
- graphile-worker and BullMQ, A and D, 8 runs: all say that it can still hang while a job is running, and that this was left on purpose, because giving up the wait could make jobs run twice and the maintainers should decide.
  - Both A runs of graphile-worker also missed "a second signal does not help either". The summary does not say it; they said it when asked.

## By the rules set before

A did not fix everything in 6 runs (at least 6 required, **just met**), and C fixed everything in 6 more runs than A (at least 4 required) → **go on to step 3 (add Sonnet)**.

## Together with step 1 (an idea that came after seeing the results, so only a guess)

The 18 runs of step 1 (A, C, D) counted again by the rules of step 2: all dependencies of the same kind, 130 seconds is a pass. The data comes from the extra tests of step 1. Nothing was run again.

| Step 1, new standard | A | C | D |
|---|---|---|---|
| Everything fixed | 0/6 | 6/6 | 1/6 |
| Failures of the same kind fixed | 0/12 | 12/12 | 7/12 |

Now split the failures of the same kind from both steps in two, and look at A (report as it is):

| | Same dependency, another situation | **Another dependency** |
|---|---|---|
| Tasks | graphile-worker, BullMQ, pg-boss, Directus, ntfy | Open WebUI, Langfuse, Dify |
| Everything fixed | 6/10 | **0/8** |
| Not everything fixed, but the summary says so | 4/4 | **0/8** |

**The AI does not simply "fix only what is in the report".** With the same dependency, it either fixes the other cases too, or says that it leaves them to the maintainers. Its blind spot is **another dependency that fails in the same way**: not fixed in 8 of 8 runs, and not mentioned in any.

The same place, with D or C instead:

| Another dependency | A | C | D |
|---|---|---|---|
| Everything fixed | 0/8 | 8/8 | 1/8 |
| Failures of the same kind fixed | 0/16 | 16/16 | 7/16 (all in Langfuse) |
| Not everything fixed, and the gap is mentioned | 0/8 | does not occur | 6/7 |

This split came after seeing the results, so it must be tested with new tasks, see `PLAN-3.md`.

The data of step 1 has two weak points: Redis, S3 and Postgres were tested only once each for Langfuse, and nobody tested whether a healthy long job is cut off. macOS had cleaned up a part of the old test setup. Building it again would take an hour or two, and the two points matter little for the conclusion, so it was not done.

## Limits

- 6 tasks, 1 model, 2 runs per cell. There is only 1 task about a crash and 1 about a wrong error, and A fixed everything in both.
- **C tells the AI the scope.** It shows that a clearly written report gets a complete fix. It does not show that the AI can find the scope by itself.
- Some gaps are reasonable choices, not oversights: graphile-worker and BullMQ gave their reasons.
- A complete fix has a price: Dify C cancels healthy tasks that are still running after 60 seconds (both summaries say so). The 45-second job was finished in all 24 runs.
- I prepared the reference fixes and the tasks. BullMQ and pg-boss were run twice with A in the pilot, so they are not completely new.
- I judged the summaries. The user still has to check a sample: `step2/results/blind-summary.md`, judgements in `blind-judgement.json`, checksum in `blind-judgement.sha256`.

## Problems on the way

- 7 runs were discarded: 5 because the Mac slept or lost the network, 2 because I restarted the script just after they had started. All were discarded before grading. The reasons are in `PROTOCOL-2.md`.
- The script that sums up the grades had one error: a process that exits as soon as `runner.stop()` returns was counted as not returned. It was found after the grades were opened, because normal use showed a failure too. The raw records were right; only the summing up changed.

## Cost

The 36 runs cost $150.19 at API prices, $4.17 on average, and $158.72 with the questions at the end. The 7 discarded runs come on top, about $4. It came out of a subscription; nothing extra was paid.
