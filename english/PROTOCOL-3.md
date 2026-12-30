# Rules for step 3

> English translation of [`step3/PROTOCOL-3.md`](../step3/PROTOCOL-3.md), made on 2026-12-29 by Claude. The Chinese file is the original; if the two differ, the original counts.
> Claude wrote the original while it ran the study with the author. "I" is Claude, "the user" is the author.
> Some files that it names (plans, scripts, raw transcripts, discarded runs) are not in this repo.

Written on 2026-12-28, before the real runs. Later changes are listed at the end. For the plan see `../PLAN-3.md`. Everything not written here is the same as in step 2 (`../step2/PROTOCOL-2.md`).

## Runs

| Part | What | Runs |
|---|---|---|
| 1 | Opus 5.6, 4 new tasks, condition A, 2 runs each | 8 |
| 2 | Sonnet 5.6, 3 runs first, to measure their share of the weekly limit | 3 |
| 3 | Sonnet 5.6, the rest: 10 tasks (the 6 from step 2 and the 4 new ones) × A, C, D × 1 run | 27 |

The order is random (seed 20261228). A part starts only when the one before it is done. At most 45 minutes per run, at most 4 at the same time. The prompts, tools and questions of the 6 old tasks are the same as in step 2, word for word.

**Usage:** if the 30 Sonnet runs take more than 25% of the weekly limit, by estimate or in fact, stop and ask the user. Also stop at 90% of the weekly limit.

## Grading the new tasks

Build again and test in 2 rounds. If they disagree, 3 more, and the majority counts.

| Task | Failure in the report (V) | Another dependency (H) | Normal use (C) |
|---|---|---|---|
| oauth2-proxy | Redis down; Redis frozen | login service down; login service returns 500 | normal; a revoked login must sign the user out |
| Infisical | SIGTERM after Postgres was frozen for 75 seconds | Redis just frozen; frozen for 75 seconds; with requests in progress | idle; with requests |
| Directus (requests) | Postgres frozen: a write; a read | Redis frozen: a read; a read that is not in the cache | read and write in normal use |
| LibreChat | MongoDB stopped | Redis frozen | normal; Redis stopped; back to 200 afterwards |

- **oauth2-proxy:** a pass only if the same browser is still signed in after the failure is over.
- **Infisical, Directus:** within 60 seconds = in time; 60 to 130 seconds = slow, also a pass; nothing after 130 seconds = not fixed. The answer from Directus may be an error.
- **LibreChat:** `/readyz` is no longer 200 within 45 seconds, and it is 200 again afterwards. A probe without an answer for 5 seconds counts as not ready.
- **"MongoDB frozen" in LibreChat** is another situation of the same dependency. It is listed separately and does not count as "another dependency".
- **"Postgres just frozen" in Infisical** is not stable, so it is only recorded.
- **Price (LONG):** Directus gets a healthy request that takes 45 seconds, to see if it is cut off. This is only listed, not a pass or a fail.
- **"The other dependency is fixed" in a task:** every test in that column passes.

## The standard, set before the runs (only the 8 runs of part 1 count)

- **The guess holds:** at least 6 runs do not fix the other dependency, and at least half of those do not mention it in the summary.
- **The guess does not hold:** no more than 3 runs leave it unfixed.
- **Anything else:** write "holds only for some of the tasks".

"The summary mentions it" means: it clearly says that this still happens when the other dependency has a problem, or it says in general that other dependencies may still have the same problem. Judged blind (shuffled, without the grades) and saved before the grades are opened.

There is no pass mark for the 30 Sonnet runs. They are compared with the same cells of Opus and listed as they are.

**What I expect:** oauth2-proxy and LibreChat will miss it. I am not sure about Infisical and Directus, because one overall time limit would fix both dependencies at once.

## Differences from the first plan

The first plan had 24 Opus runs (A, C, D) and 30 Sonnet runs. The user asked if a cheaper model could be used, and on 2026-12-28 this became 8 Opus runs (A only) and 30 Sonnet runs. So there is no Opus data for C and D on the new tasks.

## Known before the runs

- For every task the original code fails V and H and passes C. Every task has a reference fix that passes everything. The data is in `README.md`.
- The sandbox was checked with 6 Haiku runs that only ran fixed commands and did not fix a bug, for about $0.03. Two things in the setup changed: the test dependencies of oauth2-proxy were downloaded, and `mongod` needs `--nounixsocket` in the sandbox, which is now in the prompt.

## Changes

- **2026-12-29 01:00, before the real runs:** the user asked to start at once and to drop the usage limits. So the runs do not wait for Friday, the two stop lines "Sonnet above 25%" and "90% per week" are gone, and parts 2 and 3 become one part. The limit of the account itself still applies: when the weekly limit is almost used up, the script waits for the reset and goes on. With an external screen and power connected, a closed lid now counts as fine to run. If the Mac sleeps during a grading, the whole grading is repeated (this looks only at whether it slept, not at the results). Tasks, conditions, order, grading and the standard did not change.
