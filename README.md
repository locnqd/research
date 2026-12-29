# Research

This repository collects dated evidence for choosing AI models and coding agents. It is an independent work and is not affiliated with, sponsored by or endorsed by any company named in it. The table below gives a suggested first choice for each kind of work, with a confidence level and a link to the evidence.

## Model suggestions by task

<!-- task-table -->
| Task | Suggested first choice | Confidence | Checked | Evidence |
|---|---|---|---|---|
| Strict review of rules, documentation and test tooling | GPT-6.3 Astra, followed by a second reviewer from a different company | Medium | 2026-12-29 | [Replay for this repository, with one Astra run](notes/2026-12-22-code-review-replay.md) |
| Review of application code | Claude Sonnet 5.6 at `low` effort. Opus 5.6 at `low` finds slightly more at twice the token price | Medium | 2026-12-29 | [One outside benchmark](notes/2026-12-22-choosing-a-model.md#review-of-application-code) |
| Complex coding | Claude Opus 5.6 at `low` or `medium` effort. Sonnet 5.6 at `medium` costs less but scores lower | Medium | 2026-12-29 | [One outside benchmark, whose figures can be read only at the source](notes/2026-12-22-choosing-a-model.md#complex-coding) |
| Long terminal tasks | GPT-6.3 Astra, or Claude Opus 5.6 at lower cost. The difference between their scores is smaller than the standard error of either | Medium | 2026-12-29 | [One outside benchmark](notes/2026-12-22-choosing-a-model.md#long-terminal-tasks) |
| Code migration | GPT-6.3 Astra | Low | 2026-12-29 | [One outside benchmark, without the newest models](notes/2026-12-22-choosing-a-model.md#code-migration) |
| Everyday coding with a clear scope | Claude Sonnet 5.6 or GPT-6.2 Sol | Low | 2026-12-29 | [Vendor advice, and six small tasks with one run each that included Sonnet but not Sol](notes/2026-12-22-choosing-a-model.md#everyday-coding) |
| Business workflows across several apps | Gemini 4 Neon at `xhigh` effort, or Claude Opus 5.6 at `high` for about half the cost | Medium | 2026-12-29 | [One outside benchmark](notes/2026-12-22-choosing-a-model.md#business-workflows) |
| Reading very long inputs (256K to 1M tokens) | Gemini 4 Neon | Low | 2026-12-29 | [Google's own test, with older competing models](notes/2026-12-22-choosing-a-model.md#very-long-inputs) |
| Extracting and sorting at high volume | GPT-6 Luna or Claude Haiku 5.5, with Haiku prompts kept under 100K tokens | Low | 2026-12-29 | [Vendor advice and price](notes/2026-12-22-choosing-a-model.md#high-volume-extraction) |
<!-- end -->

**Effort** is a setting that controls how much a model reasons before it answers. Higher levels usually cost more. Where the table names no level, the evidence does not settle one.

**Confidence** describes the evidence, not the model. "Medium" means one independent comparison or a limited test run for this repository. "Low" means vendor advice, a vendor's test of its own model, or a ranking without the newest models. No row is currently rated "High". The [method page](METHOD.md#confidence) defines each level.

Each row is a starting point to be tested on the reader's own work. No direct evidence was found for some tasks, such as web research. These are listed under [gaps](notes/2026-12-22-choosing-a-model.md#gaps-and-risks).

## Notes

### Current answers

These notes say what holds today. Their sources are opened again at least every 90 days.

- **[Model selection by task](notes/2026-12-22-choosing-a-model.md).** This note gives the evidence behind each row of the table above.
- **[Context compaction in coding agents](notes/2026-12-22-context-compaction.md).** Claude Code, Codex and OpenCode follow different rules for shortening a long conversation. With default settings, some models pass a price increase before compaction starts.

### Measurements

These notes report tests made by the author of this repository. Each describes what was seen on its date. It is not refreshed, and it is marked as superseded when a newer test replaces it.

- **[Detection of known serious defects by AI reviewers](notes/2026-12-22-code-review-replay.md).** The replay gave six past pull requests to GPT-6.3 Astra (Astra), Gemini 4 Neon (Neon), Claude Opus 5.6 (Opus) and Claude Fable 5.2 (Fable). A blocker is a defect serious enough to stop a merge. Astra reported 22 of 28 known blockers in the replay, compared with 9 to 14 in four Neon runs, 9 to 11 in seven Opus runs at `medium` to `xhigh` effort, 16 to 17 in two Opus runs at `max`, and 10 in one Fable run. The answer key came from an earlier Astra model, which may favor Astra. Confidence is medium for this kind of review and low for others. The [score for every defect](data/review-replay/README.md) is published.
- **[Six models as builders of small code changes](notes/2026-12-24-builder-models.md).** With a full task description, each of six models passed at least 241 of 247 hidden tests, one run per task. Prices differed far more than results. Confidence in the differences between models is low. The [results of all 54 scored runs](data/builder-benchmark/README.md) are published.
- **[Plain text search or ranked search for coding agents](notes/2026-12-21-text-search-or-ranked-search.md).** Five models found the right file about equally often with both. Ranked search used more tokens for three of them. Confidence is low beyond these files and models.
- **[Markdown or JSON for a plan that an agent updates](notes/2026-12-22-plan-file-formats.md).** The test found no difference between three file formats and counts as inconclusive under the rule fixed beforehand. Confidence is low.

Older notes on working with agents, such as writing task descriptions and arranging reviews, remain in the [archive of workcharter](https://github.com/locnqd/workcharter/tree/0a78e2c2973b9692b4ca88957a251037cd944710/work/research). They are not maintained.

## Reliability and conflicts of interest

AI models carried out the research, the scoring and the writing. Some of the compared models also took part in making this repository. Opus 5.6 wrote it. Neon, Opus and Astra reviewed it at different stages, and all three also competed in the replay and scored some of its runs. GPT-6.2 Sol, which is compared in other tests, helped to check the sources. The seven later Opus runs in the effort comparison were scored only by Sonnet 5.5 and Opus 5.6, which come from the same company. In the builder benchmark, Claude models prepared the tasks, and Opus 5.6, one of the compared models, wrote the note. No person has rescored the replay. The [method page](METHOD.md) describes the safeguards and their limits.

The history of this repository starts on 2026-12-29. Earlier versions, from 2026-12-22 on, are kept in a private repository, together with their history. A reader therefore cannot follow how the texts changed before that date. The [method page](METHOD.md#earlier-versions) says what happened in that time.

A table row or current answer that has not been checked for 90 days should be treated as possibly outdated. A weekly automatic check reports this as an error, but GitHub pauses such checks when a public repository has had no activity for 60 days.

## Reuse

Our own text and data are licensed under [CC BY 4.0](LICENSE), and the scripts under [MIT](LICENSE-CODE). They cover only our own work. They do not cover figures, quotations, names or trademarks of others, which stay subject to the rights and terms of their owners. To cite this work, use [CITATION.cff](CITATION.cff). Corrections are welcome as an issue that includes a source.
