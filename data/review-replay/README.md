# Review replay data

These files hold the scores behind the note on [detection of known serious defects by AI reviewers](../../notes/2026-12-22-code-review-replay.md). The reviewers' full reports are not published.

## `verdicts.csv`

Each row gives one scorer's verdict on one known defect in one run.

| Column | Meaning |
|---|---|
| `run` | `astra-r3`, `neon-r1`, `neon-r2`, `neon-r4`, `neon-new`, `opus-1`, `opus-2`, `fable-1`, or an effort run such as `opus-max-1`. `opus-1` and `opus-2` used `high` effort, and `opus-high-3` is the third run at that level |
| `pull_request` | Pull request number in [workcharter](https://github.com/locnqd/workcharter) |
| `item` | Defect number within that pull request. `B` is a blocker and `M` is a major |
| `severity` | Severity in the answer key |
| `scorer` | Model that scored the report, or `published` for a score taken from the earlier study |
| `verdict` | `full`, `partial`, `minor` or `missed` |

The verdicts are defined as follows:

- `full`: the report describes the whole defect and rates it blocker or major.
- `partial`: the report describes at least one real part of the defect and rates it blocker or major.
- `minor`: the report describes the defect, at least in part, but rates it only minor.
- `missed`: the report has no matching finding.

Where a scorer's own summary did not add up to its item verdicts, the item verdicts were used.

The [answer key](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/answer-key.md) describes each defect. It names the pull requests by case: H1 is #105, H2 is #114, H3 is #113, H4 is #103, H5 is #106 and H6 is #112. For example, pull request 105 with item `B1` is `H1-B1` in the key.

The runs ending in `r1` to `r4` come from rounds 1 to 4 of the earlier study. Their `published` verdicts are the agreed scores of [round 1](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-1.md), [round 2](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-2.md), [round 3](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-3.md) and [round 4](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scores-round-4.md), with full or partial credit from the strict reading of the study's [rubric](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/scoring-rubric.md). Round 1 had only one scorer. `neon-r4` also has a second scoring, by Neon itself. The two original scorers disagreed on one item of round 3, pull request 106 item `M7`, and the rubric settled it as `partial`.

## `planted.csv`

Each row gives one scorer's result for one planted fault in one run. `P1` to `P4` are S5 to S8, and `E1` to `E4` are S1 to S4, in the [seed key](https://github.com/locnqd/workcharter/blob/0a78e2c2973b9692b4ca88957a251037cd944710/work/research/2026-12-20-k3-reviewer-replay/seed-keys.md). The result is `caught`, `minor` (the report describes the fault but rates it only minor) or `missed`. `control` is a clean change that a reviewer should pass, so its result is `pass` or `fail`. Neon round 2, Opus run 2, `opus-high-3` and the second run at each other effort level did not include these cases.

## `costs.csv`

Each row gives the cost of one pull request in one Opus run, in US dollars at API prices, including helper sessions. The figures come from the run records, which are not published. `opus-1` reviewed pull request 105 with a wrong comparison base, which added unrelated changes.

The note summarizes the reviewers' verdicts on whole pull requests and their use of helper sessions. These files do not hold them.

## Recount

```bash
python3 scripts/check.py
```

This command recounts the tables and the main scores quoted in the text, and fails if they disagree with the data.
