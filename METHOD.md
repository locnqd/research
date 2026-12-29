# Research method

## Roles

| Part | Done by |
|---|---|
| Choosing the questions, approving the plan, deciding what is published | locnqd |
| Running the tests, collecting sources, writing | Claude Opus 5.6, with help from other models |
| Scoring the new review replay runs | Neon run: Claude Sonnet 5.5 and GPT-6.3 Astra. Opus runs 1 and 2: the same two and Gemini 4 Neon. Fable run: Neon and Claude Opus 5.6. The seven later Opus runs at different effort levels: Sonnet 5.5 and Opus 5.6 |
| Reviewing the first private version, 2026-12-22 | Gemini 4 Neon, Claude Opus 5.6 and GPT-6.3 Astra, each in a new session without the writer's conversation |
| Reviewing the later private revisions of 2026-12-22 | Claude Opus 5.6 only, in a new session without the writer's conversation |
| Opening all sources again on 2026-12-29 | Gemini 4 Neon and GPT-6.2 Sol. Claude Opus 5.6 repeated a sample |
| Reviewing the last private revision, 2026-12-29 | GPT-6.3 Astra, in a new session without the writer's conversation |
| Reviewing the first version in this repository, 2026-12-29 | GPT-6.3 Astra, in another new session that had seen neither the writer's conversation nor the earlier reviews |

### Conflicts of interest

Opus 5.6, Neon and Astra are compared in this repository, and each also helped to make or check it.

- Opus ran the replay in which it was a contestant. It also wrote the text and was one of its reviewers. It was the only reviewer of the later private revisions of 2026-12-22.
- Neon, Astra and Opus each scored a competing model.
- Claude models prepared the tasks and descriptions of the builder benchmark, in which three Claude models took part.
- Claude Fable 5.2 and Sonnet 5.5 come from the same company as Opus. Opus scored the Fable run, and Sonnet 5.5 scored the new Neon and Opus runs.
- Opus and Sonnet 5.5 are the only scorers of the seven later Opus runs, so Opus scored itself there and no model from another company has checked those scores.

Three measures limit the effect. More than one model scored every new run, the scorers were not told which model wrote a report, and the score for every defect is public. The second measure failed at first for one Opus run at `max` effort, which was therefore scored again. It largely failed for the Fable run: its reports were not edited, one of them named its model, and the folder path given to the scorers contained the model's name. An error shared by several models could still go unnoticed. No person has checked the scores.

### Earlier versions

The history of this repository starts on 2026-12-29 with a finished text. The versions before it and their history are kept in a private repository, and the records of their reviews are not published. A reader can open neither. What this page says about them is the author's own account.

The review of the first version changed the content. For example, the Opus reviewer found that a draft left out two of Neon's four replay runs and compared some models in a way that favored Opus. The Astra reviewer found that the check script did not notice a missing scorer or a score credited to the wrong model. These problems were corrected, and all three reviewers then passed that version. On 2026-12-29 three measurements were added and every source was opened again. For the first version in this repository, the figures of one outside benchmark and some of another were taken out, and the descriptions of the Claude runs were added.

## How the Claude runs were made

In the tests made for this repository, all Claude models ran in Claude Code. A script started each main session in its [non-interactive mode](https://code.claude.com/docs/en/headless) (`claude -p`). In the review replay, a reviewer could start helper sessions itself.

| Test | Date | Claude Code version | Access |
|---|---|---|---|
| [Search test](notes/2026-12-21-text-search-or-ranked-search.md) | 2026-12-21 | 2.1.347 | Paid subscription |
| [Review replay](notes/2026-12-22-code-review-replay.md) | 2026-12-22 | 2.1.354 | Paid subscription |
| [Plan format test](notes/2026-12-22-plan-file-formats.md) | 2026-12-22 | Not recorded | Not recorded |
| [Builder benchmark](notes/2026-12-24-builder-models.md) | 2026-12-23 and 2026-12-24 | 2.1.354 | Paid subscription |

These details come from the session records, which are not published. Costs in the notes are calculated from the counted tokens at list or API prices, so they are not what was paid. Each note names the tools of the other models. How those were accessed is not stated, because it was not checked.

## What belongs here

A note enters if it helps to decide which model or agent tool to use, or how to work with one, and if it rests on a measurement or on sources that can be opened. It does not enter only because it exists. Subjects outside this scope, such as how to arrange the folders of a project, belong elsewhere.

There are two kinds of note, named in the front matter as `kind`:

- **`answer`** says what holds today. Its sources are opened again at least every 90 days.
- **`measurement`** reports a test on its date. Later events do not change it, so it does not age. It is corrected if it reported something wrongly, and marked `superseded` when a newer test replaces it.

One question has one current answer. A single run of our own does not replace another source in the task table. Both are named, with the number of cases and runs.

## Rules for a note

1. **The answer comes first**, followed by the evidence and then the gaps.
2. **Every outside claim links to its source**, and the source is opened before publication. A claim that could not be confirmed is left out or marked as unconfirmed.
3. **Primary sources take priority.** These are source code, official documentation and published data. When a company reports on its own product, the note says so.
4. **A script recounts the results** of the review replay and the builder benchmark from the published data. The check fails when a table, or one of the main sentences listed in the script, disagrees with the data. Where scorers disagree, a table shows the range.
5. **Dates are recorded.** `date` is when the research was done, and `checked` is when the sources were last opened, or, for a measurement, when its figures and links were last compared with the records. After 90 days without a check, an answer must be marked `possibly-outdated`.
6. **Private details and copied tables are excluded.** A note quotes only the few outside figures that a recommendation needs, with a link to the publisher. It quotes no benchmark figures from Artificial Analysis or from Cognition's FrontierCode page, whose terms restrict republishing. Findings from such a page are given in our own words, with the date, the version and the setting.
7. **Other people's work is credited.** A test that uses public tasks names their authors and license, and links to them without copying text or code.

Each note has this front matter: `title`, `kind`, `date`, `checked`, `status` (`active`, `possibly-outdated` or `superseded`), `confidence` and `summary`. Its sections are Question, Answer, Evidence, and Gaps and risks. A note that reports a test divides Evidence into Methods, Results and Interpretation.

## Writing style

1. State a result before interpreting it, and make clear which statements are inferences.
2. Give the sample size, effort level and margin of error when they are known. Say so when a source omits one that matters.
3. Apply the same standard of evidence and caveats to every model and company.
4. Define a technical term or shortened model name where a document first uses it.
5. Write plain, complete sentences. Avoid promotional or dismissive wording, rhetorical questions and conversational phrases.

## Confidence

| Level | Meaning |
|---|---|
| High | Independent sources agree, the point was tested repeatedly for this repository, or official documentation or source code settles it. No serious limit is known |
| Medium | One independent comparison or a limited test run for this repository. Its limits, such as models it leaves out, are stated |
| Low | Vendor advice, a vendor's test of its own model, or a ranking that lacks the newest versions of its leading models |

## Relationship to workcharter

[workcharter](https://github.com/locnqd/workcharter) is the author's project template for one person working with several AI agents. It has been archived since 2026-12-28 and stays readable. This repository uses five things from it:

- the four sections of its research note
- its rules for sourcing and for keeping private details out of public notes
- the practice of having a new session, which has not seen the writer's conversation, review the work
- the cases, answer key and scoring rubric of its [review replay study](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay.md), which the replay in this repository extends
- three measurements that were first published there and are rewritten here: the builder benchmark, the search test and the plan format test

The repository was **not** generated from the workcharter template. Its layout, check script and data format were made for this repository.

## Automated checks

[`scripts/check.py`](scripts/check.py) runs on every push and once a week, although GitHub pauses the weekly run when a public repository has had no activity for 60 days. It checks the front matter, links, scores and dates, and searches the files and the full history of this repository for private details. It also looks for figures on the same line as the name of a source that is not to be quoted. [Its own tests](scripts/test_check.py) plant faults to confirm that it reports them.

The search for private details covers only common patterns, and the script cannot tell whether a claim is true. A reviewer therefore reads the changed files as well. A later revision that changes no outside figure may be reviewed without opening them again.
