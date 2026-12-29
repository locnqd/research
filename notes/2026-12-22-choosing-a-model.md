---
title: "Model selection by task"
kind: answer
date: 2026-12-22
checked: 2026-12-29
status: active
confidence: medium
summary: The evidence behind each row of the task table, with who ran each test, where results disagree and what is still untested.
---
# Model selection by task

## Question

Which model is a reasonable first choice for a given kind of work, and how strong is the evidence?

## Answer

The [task table](../README.md#model-suggestions-by-task) gives a suggestion for each task. Three findings apply across the table:

- **No model ranks first on every task.** GPT-6.3 Astra (Astra) ranks first in this repository's review replay, a terminal benchmark and a code migration benchmark. Claude Opus 5.6 came out ahead in a benchmark of mergeable code. Gemini 4 Neon (Neon) ranks first in a business workflow benchmark at its highest effort. For application code review, the ranking depends on the measure used.
- **Effort can matter more than the choice of model.** In the business benchmark, Neon scores 71% at `xhigh` and 55% at `high`, which is below Opus 5.6 at `high`. In the code review benchmark, by contrast, Opus 5.6 gains almost nothing between `low` and `xhigh`. In this repository's review replay it also changed little from `medium` to `xhigh`, but reported more known blockers at `max`.
- **Small differences are inconclusive.** On Terminal-Bench 4.1, the difference between first and second place is smaller than the standard error, and several cheaper models score close behind.

Overall confidence is medium at best, because most rows rest on a single source.

## Evidence

### Strict review of rules and documentation

In the [review replay](2026-12-22-code-review-replay.md), Astra reported 22 of 28 known blockers, compared with 9 to 14 in four Neon runs, 9 to 11 in seven Opus runs at `medium` to `xhigh` effort, 16 to 17 in two Opus runs at `max`, and 10 in one Claude Fable 5.2 run. A blocker is a defect serious enough to stop a merge. In its first two `high` runs Opus rated 4 and 6 known blockers as minor, and Fable rated 5. The `max` runs of Opus cost about 4 times as much as its `high` runs. Their scores are provisional, because only models from the company that makes Opus have scored them.

Three limits apply. The answer key came from an earlier Astra model, the setups differed between runs, and the test covers one repository.

### Review of application code

[CodeRabbit](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review), a company that sells code review, tested several models in its own product and published the results on 2026-12-21.

- **Low effort was sufficient for the 5.6 models.** At `low`, Opus 5.6 found 73.0% of known issues and Sonnet 5.6 found 70.3%. Opus reached its highest share, 75.5%, at `high`. Its share of critical bugs was lowest at `xhigh`. CodeRabbit advises treating small differences in critical bugs as ties, and only the drop from `high` to `xhigh` is clearly larger than the margin it names.
- **Sonnet 5.6 costs [half as much per token](https://platform.claude.com/docs/en/about-claude/pricing) as Opus 5.6.** CodeRabbit expects most teams to run Sonnet on every pull request.
- **Most comments did not match a known issue.** At `high`, the share that did match was almost the same for Opus and Sonnet. CodeRabbit describes this matched share as a minimum, because a correct comment outside its list counts as wrong.
- **GPT-6.2 Sol (Sol) found the largest share of issues overall,** at `xhigh`, but a smaller share of its comments matched than for Opus or Sonnet at `high`. At `high` it equaled Opus on all issues and found fewer critical bugs.
- **Astra had the lowest precision of Opus, Sol and Astra.** Precision here is the share of comments that matched a known issue. At `xhigh`, Astra and Opus found almost the same share of issues.
- **Where fewer comments are preferred, GPT-6.1 Terra and the older Opus 5.5 are alternatives.** At `high`, both found fewer issues than the 5.6 models, but a larger share of their comments matched.

CodeRabbit does not state the number of pull requests, and it tested no Gemini model. The figures count only comments that passed its own filter.

Astra performs less well here than in the replay. The two tests are not directly comparable, because the pull requests, answer keys, filters and scoring rules differ. The kind of change may be one reason, since the replay cases are mostly rules and documentation, but this has not been tested.

### Complex coding

[FrontierCode 2.0](https://cognition.com/frontiercode) measures whether a project's maintainers would merge the code a model writes. Maintainers of open-source projects wrote its tasks. It is run by Cognition, a company that sells coding agents and also tests its own models.

Cognition's website terms restrict republishing, so this note gives none of its figures and does not repeat its ranking. The findings below are our own summary of the page as read on 2026-12-29. The page changes when models are added, and it has to be opened to check them:

- **Opus 5.6 is the choice this page supports.** No other model did better, and more effort raised its cost far more than its score. `low` and `medium` were close in both.
- **A cheaper or a dearer Claude model did not pay off there.** Sonnet 5.6 saves money only at lower effort, where its results were clearly weaker. Fable 5.2 cost much more without doing better.
- **Neon and Astra did clearly less well than Opus**, also at the effort levels that suited them best.

The score is a weighted total of the grading criteria, not the share of changes that would be merged. The Claude models ran in Claude Code, Neon in Antigravity CLI and Astra in Codex, so each score measures a model and its tool together. The page gives no margin of error. Its "All reasoning levels" option shows every effort level.

Confidence is medium because this is one comparison by a company that makes none of the leading models. It is at the lower end of that level: no second independent source was found, and a reader cannot check the finding from this note alone.

Vendor advice differs. Anthropic's [model guide](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) recommends Opus 5.6 for complex agentic coding and the more expensive Fable 5.2 for the hardest long-running work. OpenAI's [guide](https://developers.openai.com/api/docs/guides/model-selection) recommends Astra for tracing a bug across services.

### Long terminal tasks

[Vals](https://www.vals.ai/benchmarks/terminal-bench-4-1), which sells none of the models, ran many of them on Terminal-Bench 4.1 in the same tool. Each score is the average of three runs. Some of those runs were made for version 4.0 and graded again. The effort level is not stated.

Astra ranks first with 71.7%, followed by Opus 5.6 with 67.2%. Sonnet 5.6 reaches 62.6%, and Fable 5.2, Neon and several others lie between Opus and Sonnet. The standard errors of Astra, Opus and Sonnet are each a little over 5 points. The lead of Astra over Opus, and of Opus over Sonnet, is therefore too small to rely on. Astra's lead of 9 points over Sonnet is stronger evidence, but not proof.

The costs differ clearly. A task cost $5.53 with Astra, $2.56 with Opus and $1.85 with Sonnet.

Anthropic, which makes Opus and Sonnet, [reports](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) a different order, with Opus at 73.0% and Astra at 67.3%. Unless it says otherwise, its comparison uses the highest effort that was reported.

The benchmark has 66 tasks. About three quarters lie outside ordinary software engineering, in areas such as science, operations and security.

### Code migration

Astra ranks first in [Vals Code Migration v1.1](https://www.vals.ai/benchmarks/code-migration-v1-1) with 91.8%, ahead of Sonnet 5.5 with 86.9%. The standard errors are 1.0 and 1.5 points. The score comes from hidden tests that the migrated code has to pass. The benchmark uses 40 source repositories, and Astra cost $71.86 per test.

Opus 5.6, Sonnet 5.6, Neon and Sol were not in the ranking on the check date, so the order could change.

### Everyday coding

This row rests on vendor advice and one small test for this repository.

Anthropic suggests [Sonnet 5.6](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) for well-scoped coding such as bug fixes. OpenAI suggests [Sol](https://developers.openai.com/api/docs/guides/model-selection) at `medium` for fixing bugs and adding features. CodeRabbit also recommends Sonnet 5.6 for everyday coding, based on its behavior in review tests, and warns that it sometimes makes changes that were not requested.

At base rates, [Sonnet 5.6](https://platform.claude.com/docs/en/about-claude/pricing) and [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) both cost $2 per million input tokens and $10 per million output tokens.

On [FrontierCode 2.0](https://cognition.com/frontiercode), read on 2026-12-29, Sonnet in Claude Code at `medium` scored higher than Sol in Codex at `max`, its best level, and cost less per run. That benchmark tests harder work than this row describes. As [explained above](#complex-coding), its figures are not given here.

In this repository's [builder benchmark](2026-12-24-builder-models.md), Sonnet at `high` effort passed all 247 hidden tests of six small tasks, one run each. So did Opus 5.6 and Haiku 5.5, and three cheaper models from other companies passed 241 to 246. Sonnet cost 66% of the list price of Opus over five tasks. Sol was not tested. The test supports Sonnet as a sufficient choice for clear tasks, but it does not show that Sonnet is better than a cheaper model. With one run per task it does not settle the row, so the table still names Sonnet and Sol, with low confidence.

### Business workflows

[AutomationBench 1.5](https://zapier.com/benchmarks) has 100 tasks in simulated companies with email, customer records, calendars and other apps. It is run by Zapier, which sells automation, not models. A task counts only if the model solves it in all five attempts.

Neon ranks first with 71% at `xhigh`, for $2.15 per task. That lead depends on the effort level. At `high`, Neon's [default](https://ai.google.dev/gemini-api/docs/choosing-a-model), it reaches 55%. Opus 5.6 reaches 59% at `high`, for $0.97 per task, and 63% at `max`. The costs are Zapier's estimates from public API prices.

At `high` the two models are close. Opus solved 4 more tasks out of 100 in all five attempts, but Neon had the better average over single attempts. Astra reached 45% at `xhigh`, its best result. Sol had no result on this version.

Even the best result fails about three tasks in ten at least once, so the output needs checking.

### Very long inputs

Google's [model card](https://deepmind.google/models/model-cards/gemini-4-neon/) reports results on the breadth-first search part of GraphWalks, with 256K to 1M tokens. The F1 scores are 95.2% for Neon, 80.1% for Sol and 66.8% for Opus 5.5. Google ran this test itself on 200 problems, by default with each model's highest thinking setting ([method](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_model_evaluation.pdf)).

Google tested its own model, and the card predates Opus 5.6 and Astra 6.3. The task consists of following links in a large graph, which is not the same as understanding a long document.

### High-volume extraction

OpenAI describes [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) as its most efficient model for focused, high-volume tasks. Anthropic describes [Haiku 5.5](https://platform.claude.com/docs/en/about-claude/models/overview) as its model for high-volume classification, extraction and routing. Both cost $0.10 per million input tokens and $0.50 per million output tokens.

The prices diverge for long prompts. Above 100,000 input tokens, a whole Haiku request costs [five times as much](https://platform.claude.com/docs/en/about-claude/pricing). Luna's price rises only above 272,000 tokens, to twice the input price and 1.5 times the output price.

Google suggests [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/choosing-a-model) for similar work. The quality of these models was not compared.

## Gaps and risks

- **Tasks without evidence.** No direct evidence that could be cited was found for web research, interface design, writing or planning, so the table has no row for them.
- **Recent releases.** Opus 5.6 and Sonnet 5.6 were released shortly before the check date. Early results often change.
- **Limited transfer.** Scores depend on the tool, the effort level and the tasks. Before switching models, compare two of them on a few tasks from the intended work.
- **Few quoted figures.** The figures above are those on which the suggestions depend. The linked pages hold the full results. Artificial Analysis does not allow its benchmark data to be republished, so this note does not quote it. The figures of FrontierCode are left out for a similar reason.
- **Little original testing.** The first row rests on a test made for this repository, and the row on everyday coding partly does. The other rows depend on sources that were read but not reproduced.
- **Check of 2026-12-29.** Every linked source was opened again. No figure, rank or price quoted here had changed, and the code migration ranking still lacked the models named above.
