---
title: "Plain text search or ranked search for coding agents"
kind: measurement
date: 2026-12-21
checked: 2026-12-29
status: active
confidence: low
summary: Five models looked for 15 answers in 252 Markdown files, once with plain text search and once with a ranked search tool. Accuracy was about equal, and ranked search used more tokens for three of the five.
---
# Plain text search or ranked search for coding agents

## Question

Does a ranked search tool help a coding agent find the right section in a project's documentation, compared with plain text search such as `grep`?

## Answer

In this test, ranked search did not find more. With plain text search, the five models named the right file for 75 of 75 answers, and with ranked search for 73 of 75. Ranked search used more tokens for three of the five models, about the same for one and half as many for one.

Confidence is medium for these files and these five models, and low for larger projects, where plain text search returns more irrelevant hits. Repeated runs in a much larger collection of files could change the answer, as could a test in which an agent may use both kinds of search.

## Evidence

### Methods

The files were 252 Markdown documents of one project generated from [workcharter](https://github.com/locnqd/workcharter), a project template. Each model answered the same 15 questions in two separate sessions, on 2026-12-21. The script that started them set effort `high`. The Sonnet sessions used Claude Code 2.1.347 on a paid subscription, in its [non-interactive mode](https://code.claude.com/docs/en/headless). Sol ran in Codex 0.179.0, Hydrogen in Antigravity CLI, and the other two models in OpenCode. The versions of Antigravity CLI and OpenCode were not found in the records. The instructions were the same except for the tool rule:

- **Plain text search:** `grep`, `rg`, `find`, normal reading of files, or the tool's own equivalents.
- **Ranked search:** only a small script that ranks sections with BM25, a common formula for scoring how well a text matches the words of a query, and prints a chosen section.

A script compared each answer with a key. "Right file" means that the file matches. "Exact heading" means that the file and the heading both match.

### Results

| Model | Right file, of 15: plain / ranked | Exact heading, of 15: plain / ranked | Input tokens, cached ones included: plain / ranked | Seconds: plain / ranked |
|---|---:|---:|---:|---:|
| SubQ Savant 1.4 | 15 / 14 | 4 / 4 | 650,404 / 327,670 | 113 / 138 |
| DeepSeek V4.1 Flash | 15 / 15 | 5 / 4 | 205,494 / 383,277 | 30 / 102 |
| GPT-6.2 Sol | 15 / 15 | 4 / 4 | 184,145 / 178,161 | 39 / 38 |
| Claude Sonnet 5.5 | 15 / 14 | 11 / 11 | 230,401 / 308,511 | 20 / 25 |
| Gemini 4 Hydrogen | 15 / 15 | 4 / 4 | 501,277 / 676,910 | 74 / 77 |

- **Both misses of ranked search concern the same question,** what a reviewer checks. The models chose other files that could be defended.
- **Exact headings were rarely matched with either search.** The models often named a subsection where the key names the title of the document. The file is therefore the fairer measure.
- **Token totals can be compared within one row only.** Each tool adds its own overhead to every step.

### Interpretation

For a documentation folder of a few hundred files with clear names, these runs give no reason to add a ranked search tool. They do not compare the models with each other as searchers, because the tools they ran in differ.

## Gaps and risks

- **One run per model and condition.** A difference of two answers in 150 can be chance.
- **The questions and the key were written by the builder of the search script.** They may favor one condition, and this test cannot show which.
- **Ranked search was tested alone.** In normal work an agent could combine both.
- **The tool rule was checked for two models only.** The agent that led the test reported that it had read the session records of Sonnet and Hydrogen. The stored records no longer allow this to be repeated. For the other three, only command names were counted, and these counts include the instruction text, so it is not proven that they kept to the rule.
- **Times depend on the load.** All ten sessions ran at once.
- **The session records are not published.** The table was compared again with the stored results on 2026-12-29.

This note is a rewritten version of an [earlier one](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-21-grep-vs-search-benchmark.md) in workcharter.
