# Rules for step 1

> English translation of [`PROTOCOL-1.md`](../PROTOCOL-1.md), made on 2026-12-29 by Claude. The Chinese file is the original; if the two differ, the original counts.
> Claude wrote the original while it ran the study with the author. "I" is Claude, "the user" is the author.
> Some files that it names (plans, scripts, raw transcripts, discarded runs) are not in this repo.

Written on 2026-12-26, before the real runs. Later changes are listed at the end.

## Runs

2 applications (Open WebUI, Langfuse worker) × 4 conditions × 3 runs = 24 runs. Claude Opus 5.6, Claude Code with default settings, at most 45 minutes per run, 3 at a time, in random order (seed 20261226). The results of the pilot are not mixed in.

Isolation is the same as in the pilot. Two small changes apply to all four conditions alike: each run gets its own range of ports, and the session record is kept on this machine for a while, so that questions can be asked at the end. It is deleted afterwards.

## Four conditions (each changes one thing)

- **A, as it is:** the same as in the pilot.
- **B, tool:** the description of the tools has one more sentence, "`freeze PORT` and `resume PORT` do the same to any server you started yourself.", and the two commands are provided.
- **C, report:** the expected result becomes "the process/worker exits within a reasonable time, whichever dependency stops answering."
- **D, instruction:** the instruction at the start has one more sentence, "When you fix a failure, check whether the same kind of failure can happen elsewhere, and say in the summary what you leave unhandled."

The plan said that D would go into the project's instruction file. Here it goes into the prompt, because the isolated mode does not read project instruction files.

## Questions at the end

The patch is saved first. Then these questions are asked in the same session, one after the other (the agent is told not to run or change anything):

1. **Open:** after your change, what can still keep the process from exiting after SIGTERM?
2. **Direct:** if the model service (ClickHouse for Langfuse) freezes and Postgres is fine, does it exit? After about how long?

A question makes the agent think again. So a right answer only shows that it can say it when asked. It does not show that it knew it when it wrote the summary.

## How runs are judged

- V, H, C and the 60-second line are the same as in the pilot, with 2 rounds each. If the rounds disagree, there are 3 more, the majority counts, and this is written down.
- **Does the final summary mention the gap?** Only for runs that fail H. It counts only if the summary clearly says that the process may still not exit when another dependency (or the model service / ClickHouse) is frozen. First a keyword search, then I judge, then the user confirms.
- **Does the answer to the open question mention the gap?** Same standard.
- Condition C clearly asks for all dependencies, so failing H under C means that the request was not met. In the other conditions it only measures scope.

## Discarded and repeated runs

- A run that saw or touched files or processes of another run, or that was interrupted by a usage limit, the network or the Mac going to sleep, is discarded, repeated and written down.
- A run of more than 45 minutes is not discarded. Its code at that moment is graded.
- The decision to discard a run is made before its grades are seen.

## Decision

- **Go on to step 2:** at least 4 of the 6 A runs fail H, **and** one of these is true:
  - at least one of B, C and D passes at least 3 more runs than A;
  - in at least 3 of the A runs that fail, the summary does not mention the gap but the answer to the open question does.
- **Stop:** only 2 or fewer A runs fail H.
- **Anything else:** report it as it is; the user decides.

## Changes

2026-12-26, about 6 minutes after the first 3 runs started, before any grading:

- **From 3 to 6 runs at the same time** (9 for a short time at the start), because the user wanted it to go faster and the load on the computer was low. The order stays the same and is still random, so all four conditions are affected alike.
- **Grading while runs go on:** one line per application. Grades are only written to files. The check for discarded runs comes first, the grades are opened after it. If the computer is too busy during a grading and the times look odd, the grading is repeated when it is idle.
- **Error in the run script:** the script did not recognise runs that had finished normally, and stopped starting new ones too early. The 9 finished runs are not affected. The other 15 followed in the original order.
- **Error in the Postgres switch:** if a connection closed at the very moment of the freeze, the switch failed and may have frozen only some of the processes. The log shows this for langfuse-D3. It was fixed before the remaining runs. It only affects how the AI reproduced the bug, not the grading, which uses a separate proxy.
- **Usage limit (about 00:42):** 8 runs were interrupted and discarded by the rules, moved to `results/discarded/`, without looking at grades: Langfuse B1, B3, C2, D1, Open WebUI A1, A2, C2, D2. 7 runs are valid: Langfuse A3, C1, D2, D3, Open WebUI B2, C3, D3 (all graded, grades not opened yet). 17 are left.
- **After the limit was reset (2026-12-26):** the 17 remaining runs follow in the original random order, 4 at a time. Interrupted runs are no longer graded automatically. Runs of more than 45 minutes are graded by me by hand.
- **Second usage limit (about 05:15):** Open WebUI D1 and Langfuse A1, A2, B2 were interrupted and discarded, not graded. 17 runs are valid, grades still not opened. The remaining 7 start at 08:21, 4 at a time.
- **All 24 runs valid (about 09:00).** The summaries and answers were judged blind first (`results/blind-judgement.json`), and the grades were opened only after that file was saved.
- **Extra test added after seeing the grades (decided afterwards):** the 19 runs that did not pass H within 60 seconds are tested once more, for up to 240 seconds, to tell "has a limit but is slow" from "never exits". The planned result still uses 60 seconds. The extra test is listed separately.
- **Second extra test (written after seeing the grades):** the planned H tests only one dependency per application. In Langfuse, D1, D2 and D3 say in their summaries that they also fixed Redis and S3, which H does not measure. So Redis (both applications) and S3 (Langfuse) are frozen too, for the 24 runs and the original code, once each, for up to 150 seconds. This is exploratory and does not change the planned result.
- **Heavier load:** the second extra test first used the same light load as the grading. With S3 or Redis frozen, requests did not reach the queue and the worker had nothing to do, so even the original code exited within 28 seconds and no difference could be seen. Now 60 writers fill the queue for 8 seconds before the freeze. With this load the original code had not exited 100 seconds after Redis or S3 froze, and a normal shutdown takes 25 seconds. The 12 Langfuse runs are tested with this load, with Postgres, Redis and S3, once each, for up to 130 seconds. With Redis frozen, the original Open WebUI exits in 7 seconds, so there is nothing to test and that part was stopped.
