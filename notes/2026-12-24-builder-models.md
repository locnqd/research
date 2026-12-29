---
title: "Six models as builders of small code changes"
kind: measurement
date: 2026-12-24
checked: 2026-12-29
status: active
confidence: low
summary: Six models built the same six small, clearly described changes, one run each. Nearly all hidden tests passed for every model, so the test shows prices and one failure of the task description rather than a ranking.
---
# Six models as builders of small code changes

## Question

Is a more expensive model worth its price for a small code change that is clearly described?

## Answer

On these tasks the more expensive models gave no visible advantage in the hidden tests. With a full task description, each model passed at least 241 of 247 hidden tests. There is one run per model and task, so the result shows what these runs did and is not a ranking.

- **Sonnet 5.6 matched Opus 5.6 at a lower price.** With the full description it passed the same number of hidden tests. With the issue text alone it passed the same number of the tests that ask only for what the issue or project states, but fewer hidden tests overall. It did this for 66% of the list price of Opus over five tasks, and for 50% over the three tasks with the issue text alone. It took longer on the three larger tasks.
- **Three cheaper models came close.** DeepSeek V4.1 Flash, Hy4 Flash and SubQ Savant 1.4 passed 241 to 246 of the 247 tests, for less than a tenth of the price of Opus. Haiku 5.5 passed all of them.
- **The one clear difference followed an incomplete task description.** On one task the description left out a fact about a client library. Opus and Sonnet noticed the gap. The changes of the other four models passed the hidden tests but failed three of four cases with the real library. With the issue text alone, the same four passed three or four of those cases.

Confidence is medium that all six models handle clear tasks of this size, and low for every difference between them. Repeated runs, or harder tasks on which models fail, could change the answer.

## Evidence

### Methods

**Models.** Claude Opus 5.6, Claude Sonnet 5.6 and Claude Haiku 5.5 ran in Claude Code. DeepSeek V4.1 Flash, Hy4 Flash and SubQ Savant 1.4 ran in OpenCode, on the versions that OpenCode hosts. All runs used effort `high` and a limit of 60 minutes, on 2026-12-23 and 2026-12-24. The Claude runs used Claude Code 2.1.354 on a paid subscription, started by a script in its [non-interactive mode](https://code.claude.com/docs/en/headless). The version of OpenCode was not found in the records.

**Tasks.** Three tasks come from [workcharter](https://github.com/locnqd/workcharter), a project template by the author of this repository: a checker for files that an unattended agent run leaves behind (`run-checker`, the largest), a scanner for Markdown links (`link-scanner`) and a cleanup of instruction texts (`text-cleanup`). Three are public issues in open-source projects: [pydantic-ai #5829](https://github.com/pydantic/pydantic-ai/issues/5829), [any-llm #1110](https://github.com/mozilla-ai/any-llm/issues/1110) and [deepagents #3867](https://github.com/langchain-ai/deepagents/issues/3867). They were picked by a rule written down beforehand from the [SWE-rebench July 2026 tasks](https://hub.harborframework.com/datasets/ibragim-badertdinov/swe-rebench-07-2026/latest), packaged by Ibragim Badertdinov from [Nebius's SWE-rebench dataset](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The container images of that package were used for scoring. No task text, code or test from these projects is reproduced here.

**Two kinds of task description.** All six tasks ran with a full description that Claude models had prepared. The three public tasks ran a second time with only the public issue text and five short lines on where to work, how to run tests, not looking for a solution, deciding alone and adding tests. This makes 54 scored runs.

**Scoring.** Tests that the builder never saw scored each result, without network access. For any-llm, four cases were added later that use the real client library over a simulated connection. "Fair" tests ask only for what the issue or the project states. The other 11 tests of pydantic-ai and deepagents ask for details that only the full description gave, so they are not counted against a run without it.

**Prices.** These are US dollars at list price for the counted tokens, not what was paid. Claude prices come from [Anthropic's price page](https://platform.claude.com/docs/en/about-claude/pricing) and include the higher Haiku rate for requests above 100,000 tokens. The others come from [models.dev](https://models.dev), with Novita AI's prices for DeepSeek and Hy4 and SubQ's own for Savant. The rates were read on 2026-12-24 and were the same on 2026-12-29.

The [results of all 54 scored runs](../data/builder-benchmark/README.md) are public, and a script recounts both tables from them.

### Results

With the full description, six tasks:

<!-- generated:brief -->
| Model | Hidden tests passed, of 247 | Minutes, six tasks | List price, five tasks | any-llm with the real client, of 4 |
|---|---:|---:|---:|---:|
| Opus 5.6 | 247 | 82 | $8.64 | 4 |
| Sonnet 5.6 | 247 | at least 139 | $5.69 | 4 |
| Haiku 5.5 | 247 | at least 161 | $3.54 | 1 |
| DeepSeek V4.1 Flash | 246 | 107 | $0.72 | 1 |
| Hy4 Flash | 244 | 134 | $0.25 | 1 |
| SubQ Savant 1.4 | 241 | 126 | $0.41 | 1 |
<!-- end -->

Sonnet and Haiku reached the time limit on `run-checker`. Their work was scored as it stood, but their token counts are missing. The price column therefore leaves out that task for every model.

The three public tasks, with the issue text alone / with the full description:

<!-- generated:public -->
| Model | Fair hidden tests, of 9 | any-llm with the real client, of 4 | Minutes | List price |
|---|---:|---:|---:|---:|
| Opus 5.6 | 9 / 9 | 4 / 4 | 15 / 17 | $2.81 / $3.24 |
| Sonnet 5.6 | 9 / 9 | 4 / 4 | 16 / 15 | $1.41 / $1.74 |
| Haiku 5.5 | 9 / 9 | 4 / 1 | 39 / 30 | $0.28 / $0.25 |
| DeepSeek V4.1 Flash | 9 / 9 | 3 / 1 | 24 / 20 | $0.41 / $0.23 |
| Hy4 Flash | 9 / 9 | 4 / 1 | at least 85 / 31 | $0.12 / $0.10 |
| SubQ Savant 1.4 | 9 / 9 | 4 / 1 | 30 / 30 | $0.16 / $0.12 |
<!-- end -->

Hy4 reached the time limit on pydantic-ai with the issue text alone. Its price counts the tokens recorded for that run.

### Interpretation

**The incomplete description.** The description of the any-llm task allowed two forms of the client library's result. The installed version returns only one, and the description did not say that its content first needs the library's own conversion. All six models opened the library. Opus and Sonnet also ran its real response type and noticed the gap. Hy4 tried this, but its test object was rejected. The four models whose changes failed used a helper that was already in the project, which may be part of the cause. This is one task with one run per model.

**The hidden tests had the same gap.** For any-llm they replaced the library's method with a stand-in that returned a simple dictionary. All six changes made with the full description passed them, including the four that fail with the real library. With the issue text alone, the changes by Haiku and Sonnet passed 0 and 1 of these 7 tests, although both work with the real library. The seven tests are still counted in the 247.

**What this means for choosing a model.** For clear tasks of this size, the results give no reason to pay for Opus except time: it finished the six tasks in 82 minutes. Sonnet worked for at least 139 and was stopped at the time limit on one of them. They also do not show that Sonnet is better than the cheaper models, apart from the single any-llm case.

## Gaps and risks

- **One run per cell.** Small differences, including 241 against 247, may be chance. Opus and Haiku did `text-cleanup` twice, because the first run was a trial of the setup. Opus took 25 minutes in the trial and 8 in the counted run, so single times are weak evidence.
- **Most results are at the ceiling.** Six small, clear tasks say nothing about large or unclear work.
- **Two tools.** The Claude models ran in one tool and the others in another. Two to four runs shared the machine, so times depend on the load.
- **Conflict of interest.** Claude models prepared the tasks and descriptions, and Claude Opus 5.6, one of the compared models, wrote this note.
- **The fixes were already public,** so a model may have seen them in training.
- **Results with a real library exist for every model only on any-llm.** The other two public tasks may hide similar faults.
- **Three Hy4 runs stopped early with an error** and were started again.
- **Not everything is published.** The task descriptions, hidden tests and run records are not. A newer SubQ model, Savant 1.5, was listed on 2026-12-29 and was not tested.

This note is a rewritten version of an [earlier one](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-24-builder-model-benchmark.md) in workcharter, recounted from the run records on 2026-12-29. The earlier note also describes a trial of a rule for writing task descriptions, which showed no benefit.
