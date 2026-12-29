---
title: "Markdown or JSON for a plan that an agent updates"
kind: measurement
date: 2026-12-22
checked: 2026-12-29
status: active
confidence: low
summary: Three models updated the same small plan in three file formats, 18 runs in total. Every final plan was correct in every format, and the test found no difference between the formats.
---
# Markdown or JSON for a plan that an agent updates

## Question

An agent that continues somebody else's work often reads and updates a plan file. Does the format of that file, Markdown or JSON, affect how reliably it does this?

## Answer

This test found no difference. In all 18 runs the final plan had the right content, in all three formats. Under the rule fixed before the first run, the result counts as inconclusive, because runs failed for reasons that had nothing to do with the format.

Confidence is low, because the test used one small plan. Longer plans, several updates in a row, or work after a shortened conversation could show a difference.

## Evidence

### Methods

The same plan was written in three formats: a short JSON file for the current state next to a Markdown file (A), one JSON file (B) and one Markdown file (C). Each run started a new session with the same task: read where the work stopped, record an answer byte for byte, mark two steps as done, add a question and a pull request, and run a check.

| Tool | Model | Runs |
|---|---|---|
| Claude Code | Claude Sonnet, default effort | Each format twice |
| Codex | GPT-6.2 Sol, `medium` effort | Each format twice |
| Antigravity | Gemini 4 Hydrogen, `high` effort | Each format twice |

The runs took place on 2026-12-22. The Claude runs were started by a script in the [non-interactive mode](https://code.claude.com/docs/en/headless) of Claude Code. The records do not give the versions of the three tools, nor whether the runs used a subscription or an API.

The [task, the scoring script and the decision rule](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-22-plan-format/spec.md) were fixed before the first run. A run counted as successful only if the script accepted it and the session record showed that the agent had followed the prescribed steps.

### Results

| Tool | A: JSON and Markdown | B: JSON | C: Markdown |
|---|---|---|---|
| Claude Code | 0 of 2 | 0 of 2 | 0 of 2 |
| Codex | 2 of 2 | 2 of 2 | 2 of 2 |
| Antigravity | 0 of 2 | 0 of 2 | 0 of 2 |

- **No run failed on the content of the plan.** All failures of the script came from the final reply, where text around the requested JSON prevented strict reading. When only the last JSON object of each reply was read, a step outside the fixed rule, all 18 runs passed the script.
- **Claude Code wrote temporary files outside the plan folder in five of six runs,** which broke the prescribed steps.
- **Antigravity kept no complete record of its steps.** Its six runs were counted as failed, as the rule required. Three of them had passed the script.
- **The Markdown file was the smallest,** with 3,117 bytes against 4,056 for the pair of files and 5,226 for the JSON file.

### Interpretation

The successes differ by tool and not by format. They measure how strictly each tool followed instructions about its reply and its working folder, and how much of its work it records. They say little about the quality of the models.

## Gaps and risks

- **One small, invented plan,** with two runs per format and tool.
- **The check gave clear error messages,** which may have hidden differences between the formats.
- **The version of Claude Sonnet was not recorded** in the published results.
- **One score was corrected after a review.** A run in Claude Code was first counted as having followed the steps. The result did not change.

This note is a rewritten version of [earlier results](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-22-plan-format/results.md) in workcharter. The session records are not published.
