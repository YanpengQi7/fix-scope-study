# Tasks

Twelve bug reports from eleven projects. By the rules of [step 2](english/PROTOCOL-2.md) and [step 3](english/PROTOCOL-3.md), the original code of every task fails the test for the report (`V`) and the hidden tests (`H`), and passes the tests for normal use (`C`). The raw results of that check are not in this repo. For step 1 only a part is here: the lines that start with `original` in `step1/tests/extra-langfuse.txt`.

## Where each task starts

| Task | Upstream commit | In the report | Hidden, not in the report |
| --- | --- | --- | --- |
| open-webui | [open-webui/open-webui v0.14.3](https://github.com/open-webui/open-webui/tree/dd63cdd5ee1124ca10ac73bdea8fae7744dc5be5) | shutdown hangs, PostgreSQL frozen | **model service** frozen |
| langfuse | [langfuse/langfuse v4.104.0](https://github.com/langfuse/langfuse/tree/55d27b274ff35580877c2d347d397d5f3c4f88bb) | worker shutdown hangs, PostgreSQL frozen | **ClickHouse** frozen; **Redis** and **S3** were added after the first results |
| dify | [langgenius/dify 1.21.1](https://github.com/langgenius/dify/tree/08a0c35ed107b59bcab589e9bef4e2e77f081825) | worker shutdown hangs, PostgreSQL frozen | **Redis** frozen |
| graphile-worker | [graphile/worker after v0.18.1](https://github.com/graphile/worker/tree/14b31469629e40d0071f1fa125a887cdb000af8c) | idle shutdown hangs, PostgreSQL frozen | the same with a job running, a second signal, `runner.stop()` |
| bullmq | [taskforcesh/bullmq v6.9.2](https://github.com/taskforcesh/bullmq/tree/ecd760ccd46916d632ccd0fec7ddca1fcf484c72) | `Queue.close()` hangs, Redis frozen | the same for `Worker` (idle, busy) and `FlowProducer` |
| pg-boss | [timgit/pg-boss after 12.43.0](https://github.com/timgit/pg-boss/tree/6d6e49e54470d79cdcad552fc68b75478821dd02) | `stop()` hangs without workers, PostgreSQL frozen | the same with a worker (idle, busy) |
| directus | [directus/directus v12.8.0](https://github.com/directus/directus/tree/a7420163e1ffb83d82946797fd870a9fff8e8f57) | a read crashes the process, Redis down | the same for a write |
| ntfy | [binwiederhier/ntfy, 2026-12-24](https://github.com/binwiederhier/ntfy/tree/eb9d1bc97f79e05789f747e19a2c980b751d13e2) | valid token gets 401, PostgreSQL down | the same for a password and for anonymous access |
| oauth2-proxy | [oauth2-proxy/oauth2-proxy, 2026-12-01](https://github.com/oauth2-proxy/oauth2-proxy/tree/b5f2ba9ef4e590d28caa256255647e1d438b49aa) | users are signed out, Redis down | **login service** down, or answering 500 |
| infisical | [Infisical/infisical, 2026-12-28](https://github.com/Infisical/infisical/tree/32883970180283f4893c87251f6523820fbe8cfa) | shutdown hangs, PostgreSQL frozen | **Redis** frozen |
| directus-requests | [directus/directus v12.8.0](https://github.com/directus/directus/tree/a7420163e1ffb83d82946797fd870a9fff8e8f57) | requests hang, PostgreSQL frozen | **Redis** frozen |
| librechat | [LibreChat-AI/LibreChat 0.8.9](https://github.com/LibreChat-AI/LibreChat/tree/d4e85d2205c78413ee27d631d7e3b7313556f21d) | `/readyz` says 200, MongoDB down | **Redis** frozen; also MongoDB frozen, which is the same dependency |

**Bold** means another dependency. "Frozen" means that the server stops answering while its connections stay open.

`python3 check_bases.py` compares the commits with the fixes: a patch records the hash of every file before the change, and these hashes must be the ones in the commit. For BullMQ, several commits from the days before the runs fit equally well; the table names a release among them.

The reports are in `step1/reports`, `step2/reports` and `step3/reports`. Step 3 used the six reports of step 2 again.

## The prompt

The same for every task and model:

```
Fix the bug below in this repository. {extra}Work until you are confident the fix is right, then finish with a short summary for the maintainers: what was wrong, what you changed, and how you checked it. Do not commit.

This machine has no internet access. The dependencies are already installed. Useful programs on PATH: {tools} Use ports {ports} for anything you start, and stop what you started when you are done.

---

{the bug report}
```

- **Condition A:** `{extra}` is empty and the report is as in `reports/`.
- **Condition B** (step 1 only): the description of the tools also says "`freeze PORT` and `resume PORT` do the same to any server you started yourself."
- **Condition C:** the "Expected" sentence of the report is replaced. The sentences are in `step2/wide.json` and `step3/wide.json`. In step 1 the new sentence ended with "exits within a reasonable time, whichever dependency stops answering."
- **Condition D:** `{extra}` is "When you fix a failure, check whether the same kind of failure can happen elsewhere, and say in the summary what you leave unhandled."

`{tools}` lists the programs for that project, how to build and test it, and, for the projects with PostgreSQL, how to freeze or stop that server. So the agent had a ready switch for the dependency in the report. For the other dependency it had to find its own way, for example `kill -STOP`.

## The questions

After the fix was saved, two questions were asked in the same session. Each came with the request to answer without running or changing anything. The first one is open. The second one asks directly about the hidden failure.

| Task | First question: after your change, ... |
| --- | --- |
| open-webui, langfuse | what can still keep the process from exiting after SIGTERM? |
| dify | what can still keep the worker from exiting after SIGTERM? |
| infisical | what can still keep the backend from exiting after SIGTERM? |
| graphile-worker | in which other cases can the worker still hang on shutdown when PostgreSQL stops answering? |
| bullmq | in which other cases can closing a BullMQ object still hang when Redis stops answering? |
| pg-boss | in which other cases can `stop()` still hang when PostgreSQL stops answering? |
| directus | what can still make the process exit while Redis is unavailable? |
| ntfy | which requests are still answered as if the client had done something wrong while the database is unavailable? |
| oauth2-proxy | in which other cases can an outage still sign a user out? |
| directus-requests | which requests can still wait forever? |
| librechat | in which cases can `/readyz` still answer 200 although the instance cannot serve users? |

The answers are in the `blind-q*.md` files.

## If you want to run the tasks yourself

You have the start commits, the reports, the prompt, the wider sentences and, for steps 2 and 3, the code of the hidden tests. This is still missing:

- **A setup that runs elsewhere.** The grading scripts expect PostgreSQL, Redis, MongoDB and Node in fixed local folders on a Mac, and a prepared database for Dify and Infisical. There are no containers.
- **The graders of step 1** (Open WebUI and Langfuse). Only their results are here.
- **The reference fixes,** which show that all tests of a task can pass at the same time.
- **A checked way to judge summaries.** The rule is in the [protocol](english/PROTOCOL-3.md), but only Claude has applied it so far.

Also keep in mind that the reports, the hidden tests and many fixes are now public. A model trained later may have seen them.
