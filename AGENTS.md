# Agent guide

This repository holds dated evidence for choosing AI models and coding agents and for working with them.

## To answer a question
- Picking a model: read the task table in `README.md`. Give the confidence and the check date with your answer.
- Reasons and numbers: open the note linked in that row. Each note starts with its question and answer.
- Do not turn a "Low" row into a firm recommendation, or treat the review replay as a general ranking. It covers six pull requests from one repository. The builder benchmark has one run per task.
- If the check date of a table row or an `answer` note is more than 90 days old, say the answer may be outdated. A `measurement` note describes its own date only.

## To change something
- Read "What belongs here" in `METHOD.md` before you add a subject. Change the existing note on a question instead of adding a second one.
- Notes are `notes/YYYY-MM-DD-<topic>.md` with the front matter and four sections described in `METHOD.md`. Follow its writing style too.
- Open every source before citing it, and update `checked` only after rechecking.
- Results live in `data/review-replay/` and `data/builder-benchmark/`. The files are fixed by a fingerprint in `scripts/check.py`. To correct one, change the data, recheck the text of its note, update the fingerprint and run `python3 scripts/check.py --write`. Never edit a generated table by hand.
- Commit with `TZ=UTC` and a GitHub no-reply address, because dates and addresses in the history can be public. Merge the same way and push the result: GitHub's merge button may record your time zone.
- State how a test was run: tool, version, date, effort, and whether it ran on a subscription or through an API. That is method, not a private detail.
- Before a push run `python3 -m unittest discover -s scripts` and `python3 scripts/check.py --history`.
- Read the original publisher of a benchmark, not only a vendor's page that quotes it. Give the effort level and margin of error when they are known.
- Keep out private details: account information, the name or price of a subscription plan, local paths, run IDs, email addresses and private links.
- Do not copy tables from other sites. Quote only the few figures a recommendation needs, with a link, and none from Artificial Analysis or Cognition's FrontierCode page. Check the terms of a new source first. Name the author and license of public tasks used in a test.
