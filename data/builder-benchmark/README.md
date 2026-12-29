# Builder benchmark data

This file holds the results behind the note on [six models as builders of small code changes](../../notes/2026-12-24-builder-models.md). The task descriptions, hidden tests and run records are not published.

## `runs.csv`

Each row is one scored run.

| Column | Meaning |
|---|---|
| `model` | Model that built the change |
| `prompt` | `brief` for the full task description, `issue` for the public issue text with five short lines |
| `task` | `pydantic-ai`, `any-llm` and `deepagents` are public issues. `run-checker`, `link-scanner` and `text-cleanup` come from workcharter |
| `hidden_passed`, `hidden_total` | Hidden tests passed, and their number |
| `fair_passed`, `fair_total` | The same for tests that ask only for what the issue or project states. Counted for pydantic-ai and deepagents only |
| `real_client_passed` | For any-llm, cases passed with the real client library, of 4 |
| `minutes` | Duration of the run |
| `time_limit_reached` | `yes` if the run was stopped after 60 minutes |
| `cost_usd` | List price of the counted tokens in US dollars. Empty where the token count is missing |

The hidden tests of any-llm do not show whether a change works with the real library, as the note explains.

The public tasks come from the [SWE-rebench July 2026 tasks](https://hub.harborframework.com/datasets/ibragim-badertdinov/swe-rebench-07-2026/latest), packaged by Ibragim Badertdinov from Nebius's SWE-rebench dataset ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). This file holds only results of our own runs and no material from that dataset.

## Recount

```bash
python3 scripts/check.py
```

This command recounts both tables of the note and its main figures, and fails if they disagree with the data.
