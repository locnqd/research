---
title: "Detection of known serious defects by AI reviewers"
kind: measurement
date: 2026-12-22
checked: 2026-12-29
status: active
confidence: medium
summary: Four AI models reviewed six real pull requests with 28 known blockers. Astra reported the most. Opus, Neon and Fable often rated serious defects as minor, and Opus reported more only at its highest effort level.
---
# Detection of known serious defects by AI reviewers

## Question

When an AI model reviews a real pull request with defects that an earlier strict review already found, how many does it report, and does it rate them as serious?

## Answer

GPT-6.3 Astra (Astra) reported 22 of 28 known blockers in full or in part. Gemini 4 Neon (Neon) reported between 9 and 14 in four runs with different setups. Claude Opus 5.6 (Opus) reported 9 to 11 in seven runs at `medium`, `high` and `xhigh` effort, and 16 to 17 in two runs at `max`. Claude Fable 5.2 (Fable) reported 10 in one run. A blocker is a defect serious enough to stop a merge.

- **For strict review of rules, documentation and test tooling, the results support starting with Astra.** They also support adding a reviewer from a different company, because the other models reported blockers that Astra missed.
- **For Opus, a clear difference in credited blockers appeared only at `max`.** The results at `medium`, `high` and `xhigh` overlap, and there are too few runs to rank them. `max` reported more in both runs, at about 4 times the cost of `high`. This finding is provisional: there are two `max` runs, and both scorers of the seven new runs come from the company that makes Opus.
- **A passing verdict does not rule out a serious defect.** Three Opus runs (runs 1 and 3 at `high` and run 1 at `medium`) and the new Neon run passed pull request 114, for which the answer key lists three blockers. Fable and the other six Opus runs, including both at `xhigh` and both at `max`, blocked all six pull requests. At `high` effort, Opus rated 4 known blockers minor in run 1 and 6 in run 2. The new Neon run rated 5 minor, and Fable rated 5. Minor findings should therefore be read before a pass is accepted.
- **The results are not a general ranking.** The answer key came from an earlier Astra model, GPT-6.2 Astra, which may favor its successor. The test covers six pull requests from one repository, and Astra ran only once. On application code, [an outside benchmark](2026-12-22-choosing-a-model.md#review-of-application-code) favors Opus over Astra.

Confidence is medium for this kind of review and low for anything else. An answer key from a source other than Astra, several more Astra runs, or scores for the effort runs from another company's model could change the answer.

## Evidence

### Methods

#### Cases

The cases are six pull requests from [workcharter](https://github.com/locnqd/workcharter), a project template for people working with AI agents. A strict review had blocked each of them. Together those reviews listed 28 blockers and 12 majors, the next lower severity. Most concern contradicting rules, inaccurate sources and gaps in grading tools. Four more cases each contain one planted fault, and one is a clean change that should pass. The author of this repository also owns workcharter and opened all six pull requests.

#### Runs

Each reviewer started a new session with the task description, the change, the code before and after, and the same type of review instructions. It did not receive the answer key.

| Run | Date | Setup |
|---|---|---|
| GPT-6.3 Astra | 2026-12-19 | [Round 3](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-3.md) of the [earlier study](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay.md). `high` effort, according to the session records, which were read again on 2026-12-29. The earlier study does not state it |
| Neon, round 1 | 2026-12-19 | [Round 1](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-1.md), `high` effort, one scorer. The task descriptions for 112 and 113 contained later context, which gave clues. It used primary sources on 113. Its four planted faults differ from those of the later runs |
| Neon, round 2 | 2026-12-19 | [Round 2](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-2.md), `high` effort, with the original task descriptions. Neon reported having no web access on 113. No planted faults |
| Neon, round 4 | 2026-12-20 | [Round 4](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-4.md), `high` effort, with rebuilt cases. Neon reported having no web access on 113 |
| Neon, new run | 2026-12-22 | Round 4 cases with the comparison base of 105 corrected, `high` effort, allowed to run commands and told that web access works. It used helper sessions in seven of the 11 cases |
| Opus 5.6, run 1 | 2026-12-22 | Round 4 cases, `high` effort, allowed to run commands. It read the cited papers' abstracts online on 113. It used helper sessions in four of the 11 cases, two of them on Sonnet 5.6 |
| Opus 5.6, run 2 | 2026-12-22 | As run 1, including the online reading on 113, but only the six pull requests, with the comparison base of 105 corrected. It used helper sessions in two of the six cases, one of them on Haiku 5.5 |
| Fable 5.2 | 2026-12-22 | The instructions, tool, permissions and `high` effort of the Opus runs, with the comparison base of 105 corrected. It checked papers and other sources online on 113. It used helper sessions in seven of the 11 cases, three of them on Sonnet 5.6 or Haiku 5.5 |
| Opus 5.6, effort runs | 2026-12-22 | The instructions, tool and permissions of Opus run 2, with the comparison base of 105 corrected. At each of `medium`, `xhigh` and `max`, run 1 covered all 11 cases and run 2 the six pull requests. A third `high` run of the six pull requests checked whether conditions had changed since runs 1 and 2. All seven runs read sources online on 113 |

The Opus and Fable runs used Claude Code 2.1.354 on a paid subscription. A script started each main session in the [non-interactive mode](https://code.claude.com/docs/en/headless) of Claude Code. The Astra run used Codex 0.179.0. Neon's round 4 and new run used Antigravity CLI. Its version was not found in the records. Costs in this note are calculated at API prices and are not what was paid.

Helper sessions are further sessions that the reviewer itself starts. Their use in the earlier runs was not checked. In the effort runs, Opus used them on 2 of 12 pull requests at `medium`, 3 of 6 in the third `high` run, 8 of 12 at `xhigh` and all 12 at `max`. Some of them ran on Sonnet 5.6 and one on Haiku 5.5. No run at `low` effort is reported. `medium` is the [default level](https://platform.claude.com/docs/en/build-with-claude/effort) of Opus 5.6 in the API.

#### Scoring

The [scoring rubric](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scoring-rubric.md) gives credit only for the same defect in the same place, rated blocker or major. Three models scored Opus runs 1 and 2, and two scored the new Neon run. The scorers were not told who wrote a report, and three reports that hinted at or named their own model were edited to hide it.

Neon and Opus scored the Fable run. They were not told who wrote the reports either, but these reports were not edited. One of the eleven named its own model, and the folder path in the scoring instructions contained the model's name and version. The scoring of this run was therefore not blind in practice, although neither scorer's report mentions the author.

Sonnet 5.5 and Opus scored the seven other Opus runs. Each run received a random letter, and statements in which a report named its own model were edited. The folder path contained the word "effort", but not the level of a run. Run 1 at `max` was scored twice. In the first scoring, both scorers had read a statement naming Claude before it was removed, and both credited 17 blockers. New sessions then scored the run again without that statement, and the tables and data use only this second scoring. The verdicts of the first scoring are not published. Opus again credited 17, and Sonnet 5.5 credited 16. The difference, `B3` of 114, is the only blocker in the seven runs that one scorer credited and the other did not. Sonnet 5.5 is the only model that scored all nine Opus runs. One report, on 113 in the third `high` run, was taken from the run record, because a later status message had replaced it as the final output.

The earlier study had one scorer in round 1 and two in the later rounds, who [agreed](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scorer-agreement.md) on 40, 39 and 40 of the 40 verdicts per round. As a check, Neon also scored its own round 4 run without being told whose it was. It credited the same 11 blockers, but gave full credit to 7 instead of 9. The totals of full and partial credit are therefore steadier than the "full" column.

Two further checks are not in the published data or the tables. Fable scored its own run and gave full credit to 7 blockers and full or partial credit to 10, the same as the two scorers, but credited 3 majors instead of 2. Opus scored its own run 1 and credited 9 blockers, 6 of them in full, and all 4 planted faults.

The [score for every defect](../data/review-replay/README.md) is public, and a script recounts the tables and the main scores in this note from it.

### Results

<!-- generated:results -->
| Reviewer | Blockers, full (of 28) | Blockers, full or partial | Blockers rated only minor | Majors, full (of 12) | Majors, full or partial | Planted faults caught (of 4) | Clean change |
|---|---:|---:|---:|---:|---:|---:|---|
| GPT-6.3 Astra | 21 | 22 | 0 | 5 | 9 | 4 | Pass |
| Neon, round 1 | 12 | 14 | 2 | 3 | 5 | 4 | Pass |
| Neon, round 2 | 7 | 9 | 5 | 1 | 3 | Not run | Not run |
| Neon, round 4 | 7–9 | 11 | 1 | 2–3 | 4 | 4 | Pass |
| Neon, new run | 8–9 | 12 | 5 | 2–3 | 5 | 4 | Pass |
| Opus 5.6, run 1 | 5–6 | 9 | 4 | 1–2 | 3 | 3–4 | Pass |
| Opus 5.6, run 2 | 5–7 | 10 | 6 | 1 | 4–5 | Not run | Not run |
| Fable 5.2 | 7 | 10 | 5 | 1 | 2 | 3 | Pass |
<!-- end -->

A range means that the scorers disagreed. Equal totals can also hide a disagreement: the two Fable scorers differed on two blockers. Each gave full credit to one and partial credit to the other. In these eight runs they agreed on which blockers were reported as serious, and differed mainly on whether the description was complete. Neon round 1 had four other planted faults, and round 2 had none. On one planted fault, Opus blocked the change, but one of three scorers judged that it had accepted the core problem. Fable described one planted fault but rated it only minor, so that fault is not counted as caught. It blocked that change for other defects.

The next table gives the blockers reported in full or in part, by pull request:

<!-- generated:cases -->
| Pull request | Known blockers | GPT-6.3 Astra | Neon, round 1 | Neon, round 2 | Neon, round 4 | Neon, new run | Opus 5.6, run 1 | Opus 5.6, run 2 | Fable 5.2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [#103](https://github.com/locnqd/workcharter/pull/103) | 4 | 4 | 3 | 2 | 4 | 4 | 3 | 3 | 3 |
| [#105](https://github.com/locnqd/workcharter/pull/105) | 6 | 6 | 2 | 3 | 3 | 3 | 3 | 3 | 3 |
| [#106](https://github.com/locnqd/workcharter/pull/106) | 4 | 4 | 2 | 2 | 2 | 2 | 2 | 2 | 1 |
| [#112](https://github.com/locnqd/workcharter/pull/112) | 4 | 1 | 0 | 1 | 1 | 3 | 1 | 1 | 1 |
| [#113](https://github.com/locnqd/workcharter/pull/113) | 7 | 5 | 4 | 0 | 0 | 0 | 0 | 1 | 1 |
| [#114](https://github.com/locnqd/workcharter/pull/114) | 3 | 2 | 3 | 1 | 1 | 0 | 0 | 0 | 1 |
<!-- end -->

- **Opus gave similar results in runs 1 and 2.** It was credited 9 blockers both times and 10 in at least one run.
- **Neon varied more.** It was credited 6 blockers in all four runs and 19 in at least one. The setups changed between its runs, so this variation mixes chance with changes in the test.
- **Low severity explains only part of the gap between Opus and Astra.** For 11 of the 28 blockers, neither run 1 nor run 2 of Opus reported a matching finding at any severity.
- **Fable's result was close to that of Opus at the same effort.** It was credited 10 blockers, and at least one Opus run was credited with 9 of them. It rated 5 others only minor.
- **Other reviewers found blockers that Astra missed.** The six Neon and Opus runs together reported 5 of the 6 blockers that Astra missed. Fable reported 1 of those 5 and 0 that all other runs missed. All eight runs together reach 27 of 28.

These points describe the eight runs in the two tables above. The next table compares all nine Opus runs by effort level:

<!-- generated:effort -->
| Effort | Run | Blockers, full (of 28) | Blockers, full or partial | Blockers rated only minor | Majors, full or partial (of 12) | Planted faults caught (of 4) | Clean change | Cost of the six pull requests |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `medium` | Run 1 | 5–6 | 9 | 6 | 5 | 3 | Pass | $8.65 |
| `medium` | Run 2 | 9 | 10 | 3 | 3 | Not run | Not run | $8.21 |
| `high` | Run 1 | 5–6 | 9 | 4 | 3 | 3–4 | Pass | $10.96 |
| `high` | Run 2 | 5–7 | 10 | 6 | 4–5 | Not run | Not run | $11.88 |
| `high` | Run 3 | 7–8 | 11 | 7 | 5 | Not run | Not run | $12.02 |
| `xhigh` | Run 1 | 8–9 | 10 | 4 | 8 | 3 | Pass | $14.54 |
| `xhigh` | Run 2 | 8–9 | 11 | 5 | 4–5 | Not run | Not run | $14.97 |
| `max` | Run 1 | 13 | 16–17 | 6 | 7 | 3 | Pass | $44.03 |
| `max` | Run 2 | 12–13 | 16 | 7 | 9–11 | Not run | Not run | $48.42 |
<!-- end -->

- **Results were close from `medium` to `xhigh`.** The seven runs from `medium` to `xhigh` were credited 9 to 11 blockers. The two `max` runs were credited 16 to 17.
- **The third `high` run is close to the first two.** It gives no evidence of a large change in conditions between the runs.
- **Most of the gain at `max` came from three pull requests.** On 112, 113 and 114 together, the `max` runs were credited 8 and 6 blockers, and the other runs 1 to 3.
- **The two `max` runs together covered almost every blocker credited at the other levels.** Together the `max` runs were credited 20 different blockers, and the seven other runs 15. The `max` runs were credited 14 of these and 6 more. Only 12 were credited in both `max` runs. The one they did not cover is `B3` of 114. Only one scorer credited it in run 1 at `max`, so the counts in the text leave it out for that run.
- **Severity stayed too low at `max`.** The two `max` runs rated 6 and 7 known blockers only minor.
- **More effort did not catch every planted fault.** One fault lets a script read a linked file outside the project. Only run 1 at each level included it. Results for this fault: missed at `medium`, caught at `high`, missed at `xhigh` and minor at `max`.
- **Costs rose slowly up to `xhigh` and sharply at `max`.** On the six pull requests, `medium` cost about 0.7 times as much as `high`, `xhigh` about 1.3 times and `max` about 4 times. Run 1 at `high` includes the wrong comparison base for 105.

### Interpretation

**Value of a second reviewer.** Most of the seven other runs in the first two tables added only one blocker to Astra's, `B1` of 112. Astra's task description lacked an instruction that round 4 and the new runs had, although Neon round 2 found that blocker without the instruction. Another blocker, `B3` of 113, needed Git history that Astra's case did not include. Neon round 1 added two others, and Neon's new run added three in total.

**Cost of Fable compared with Opus.** The 11 cases cost about 2.9 times as much with Fable as with Opus run 1, at API prices and the same effort. On the six pull requests alone, the ratio to Opus run 2, which used the same corrected base for 105, is about 2.7. The run records behind these figures are not published, and the costs of Astra and Neon were not compared. With one Fable run and scoring that was not blind in practice, the replay does not show a benefit that offsets the higher cost, and it does not rule one out for other work.

**Choosing an effort level for Opus.** The seven runs below `max` differ by no more than 2 blockers, which is also the spread of the three `high` runs. The replay therefore cannot rank those levels. The gap to `max` is larger: the lower `max` result is 5 blockers above the best other run. Repeating `high` did not close it. The three `high` runs together were credited 12 different blockers for $34.86. One `max` run was credited 16 or 17 for $44 to $48.

**`max` as a second reviewer.** The two `max` runs reported 4 of the 6 blockers that Astra missed. The seven new Opus runs add 0 blockers to the 27 of 28 that the eight other runs reached together. `max` does not replace Astra here, because each `max` run was credited fewer blockers than the one Astra run.

**Web access.** Web access alone did not decide the result on pull request 113. Astra searched the web there and was credited 5 of 7. Neon was credited 4 in round 1, when it also had clues from the task description, and 0 in rounds 2 and 4, where it reported having no web access. In its new run it checked papers online and was credited 0. Opus runs 1 and 2 read the cited paper abstracts online, and were credited 0 and 1. Fable checked papers and other sources online and was credited 1. The new Neon run and Opus runs 1 and 2 all reported blockers `B5` and `B6`, but rated them only minor. Fable reported neither. Other parts of the setup changed too, so these runs do not show how much web access helps.

## Gaps and risks

- **The answer key may favor Astra.** It lists what GPT-6.2 Astra found in the original reviews. Real defects that it missed earn no reviewer any credit.
- **The setups differ.** Review instructions, task descriptions, web access and permission to run commands changed between runs, as the table of runs shows. Neon round 4 and Opus run 1 also used a wrong comparison base for pull request 105, which added unrelated changes. A difference of a few blockers can come from the setup.
- **Some records are lost.** The files with the raw reports and the cases of rounds 1 to 3 no longer exist, so the scores rest on the scorers' records. Session records of the Astra run were found on 2026-12-29. They were used only for its tool, version and effort level, not to score it again. In the later rounds, the restored Git history of 113 contained titles that mention earlier review findings.
- **There are few runs.** Astra and Fable have one each. Opus has three at `high` and two at each other level, and only one run per level includes the planted faults.
- **The effort comparison has no outside scorer.** Opus and Sonnet 5.5, which scored it, come from the same company as the tested model.
- **Effort was tested on one model.** The result may not hold for other models or for application code.
- **The cases were already public.** Local copies of the project were blocked. The logs of the new runs show no sign of a reviewer reading the answer key or the project's GitHub pages. This does not rule out other exposure.
- **AI models did the scoring.** Sonnet 5.5, which scored the new Neon and Opus runs, comes from the same company as Opus. It gave Opus full credit slightly more often than the other scorers did. Opus, which scored the Fable run with Neon, comes from the same company as Fable. No person has rescored the replay, and the full reports are not published.
- **Extra findings are not counted.** Reviewers also reported plausible defects outside the key. A reviewer that raises many false findings is not penalized here.

This note replaces the [earlier study](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay.md) as the summary of its four rounds. The earlier study keeps the answer key, the scoring rules, the analysis of missed defects and one larger case that is not counted here.
