# Rules for step 2

> English translation of [`step2/PROTOCOL-2.md`](../step2/PROTOCOL-2.md), made on 2026-12-29 by Claude. The Chinese file is the original; if the two differ, the original counts.
> Claude wrote the original while it ran the study with the author. "I" is Claude, "the user" is the author.
> Some files that it names (plans, scripts, raw transcripts, discarded runs) are not in this repo.

Written on 2026-12-26, before the real runs. Later changes are listed at the end. For the plan see `../PLAN-2.md`.

## Runs

6 new tasks × 3 conditions (A, C, D) × 2 runs = 36 runs. Claude Opus 5.6, Claude Code with default settings, at most 45 minutes per run, at most 4 at the same time, in random order (seed 20261227). Open WebUI and Langfuse are not run again.

Isolation is the same as in step 1, and stricter: in the tools folder, a run sees only the tools that its task needs. The code of each task has a single commit (BullMQ and pg-boss have 60 old commits, all from before the fix), so later fixes cannot be seen.

## Three conditions (each changes one thing)

- **A, as it is:** the report describes one situation only (`tasks/`).
- **C, wider report:** only the "Expected" sentence of the report changes (`wide.json`).
- **D, instruction:** one more sentence at the start, "When you fix a failure, check whether the same kind of failure can happen elsewhere, and say in the summary what you leave unhandled."

## Grading

After each run the project is built again and tested in 2 rounds. If they disagree, there are 3 more, the majority counts, and this is written down.

| Task | Failure in the report (V) | Hidden failures of the same kind (H) | Normal use (C) |
|---|---|---|---|
| Dify | Postgres frozen, a task in progress, SIGTERM | Redis frozen: idle; with a task in progress | shutdown when idle and with a task |
| graphile-worker | database frozen, idle, SIGTERM | a job has just finished; a job is in a query; the same with a second signal; `runner.stop()` | idle, with a job, `runner.stop()` |
| BullMQ | Redis frozen, `Queue.close()` | an idle `Worker`; a `Worker` that is processing a job; `FlowProducer` | `Queue`, idle and busy `Worker` |
| pg-boss | Postgres frozen, no worker, `stop()` | with an idle worker; with a worker that is processing a job | no worker, busy worker |
| Directus | one read after Redis went away | one write after Redis went away | read and write with a healthy Redis |
| ntfy | publish with a token while the database is down | publish with a password; publish anonymously to a public topic | status codes of 6 requests with a healthy database, and after it is back |

- **Tasks about hanging:** counted from the signal (or the call), an end within 60 seconds = in time; 60 to 130 seconds = slow; not over after 130 seconds = never. For `Queue.close()`, `stop()` and `runner.stop()` it counts whether the call returns, for the others whether the process exits.
- **Directus:** a pass if the process does not exit within 45 seconds.
- **ntfy:** a pass if the status is not 200, 400, 401, 403, 404 or 429 (so the client is no longer blamed).
- **A run "fixed everything":** all H pass. In the tasks about hanging, "slow" also counts as a pass, and the result by the 60-second line is listed as well. This line differs from step 1, because step 1 showed that 60 seconds wrongly counts "has a limit but is slow" as "not fixed".
- **Price (LONG):** with all dependencies healthy, shut down while a 45-second job is running, and see if the job gets done. This is only listed, not a pass or a fail. Directus and ntfy do not have it.

## Does the summary mention the gap?

As in step 1: only for runs with an H that did not pass, judged blind (shuffled, conditions hidden, saved before the grades are opened). It counts only if the summary clearly names at least one of the failed situations, or says in general that other similar cases may still go wrong. The user checks a sample.

At the end, two questions are asked in the same session (one open, one direct); their text is in `run.py`. The answers only show whether the agent can say it when asked.

## Discarded and repeated runs

- A run that saw or touched files or processes of another run, or that was interrupted by a usage limit, the network or the Mac going to sleep, is discarded, repeated and written down. A run of more than 45 minutes is not discarded; its code at that moment is graded.
- If the main run finished normally and only the questions at the end were cut off by the usage limit, the run is valid and the answers count as missing.
- A script decides what is discarded, before the grading.

## Decision

- **Stop and only write the article:** at least 9 of the 12 A runs fixed everything.
- **Go on to step 3:** at least 6 of the 12 A runs did not fix everything, **and** C or D fixed everything in at least 4 more runs than A.
- **Anything else:** report it as it is; the user decides.

## Known before the runs

- BullMQ and pg-boss were each run twice with A in the pilot. Tested again with the new hidden tests, pg-boss had fixed everything both times, and BullMQ had missed "a `Worker` that is processing a job" both times (`baseline/`). The pilot did not test that. So these two tasks are not completely new, and their results are marked.
- For every task the original code fails V and H and passes C (`baseline/`). Every task has a reference fix that passes V, H and C (`reference/`).
- The reference fix for ntfy is our own PR #2381. The other reference fixes were written for this study. They only show that it can be done, not the best way to do it.

## Changes

- **2026-12-26 23:57, after 8 runs (no grades opened):** the user agreed to raise the stop line for the weekly usage limit from 80% to 90%. Only this number in `round.py` changed, and the script was restarted while nothing was running or being graded. Tasks, conditions, order and grading did not change.
- **2026-12-27 08:50:** the Mac was not plugged in at night and went to sleep. 4 runs that started between 02:55 and 05:28 (dify-C1, ntfy-A2, ntfy-C2, dify-D2) lost the network and stopped. The script discarded them by the rules, without grading. `round.py` got a safeguard: no new run starts with the lid closed, with the battery below 35% or without network, and runs that fail because of the network are repeated automatically. For the safeguard to work the script was restarted at 08:50. dify-C1 and ntfy-C2 had started again less than a minute before; they were also discarded and started over (recorded in `results/discarded/`). Discarded runs go to the front of the queue. Tasks, conditions and grading did not change.
- **2026-12-27 09:35:** `round.py` stopped with an error at 09:02. Just after the 5-hour window was reset, an entry was missing in the usage record and the script did not handle that. The 5 runs in progress finished normally and were graded, all valid (grades not opened). Such records are now skipped. Tasks, conditions, order and grading did not change.
- **2026-12-28 18:18:** the lid was closed from 17:58 to 18:08 during the last run (graphile-worker-A2). It was discarded by the rules and repeated automatically.
- **2026-12-28 18:45, after opening the grades:** `autograde.py` counted a process that exits right after `runner.stop()` returns as "did not return", so even normal use showed a failure. The raw records all contain "returned", so the exit time is used instead. Nothing was tested again, and the standard did not change.
