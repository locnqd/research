#!/usr/bin/env python3
"""Check this repository: front matter, task table, links, private details, scores and age.

    python3 scripts/check.py             check the files
    python3 scripts/check.py --history   also check every commit, its message and its addresses
    python3 scripts/check.py --online    also request every external link
    python3 scripts/check.py --write     rewrite the generated score tables, then check

It needs only the Python standard library. Exit code 0 means every check passed.

Private words that must not be named here can go in `.private-patterns`, one regular
expression per line. Git ignores that file, so only the owner's machine applies it.
"""
import argparse
import csv
import datetime as dt
import hashlib
import posixpath
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_AGE_DAYS = 90
# An answer says what holds today, so it ages. A measurement reports what was seen on its date, so it
# never ages. It stays as it is until a newer one supersedes it.
STATUSES = {"answer": {"active", "possibly-outdated", "superseded"}, "measurement": {"active", "superseded"}}
CONFIDENCE = {"high", "medium", "low"}
FRONT_MATTER = ("title", "kind", "date", "checked", "status", "confidence", "summary")
TEXT_SUFFIXES = {".md", ".py", ".yml", ".yaml", ".csv", ".cff", ".txt", ".json", ""}

# Each pattern describes a kind of private detail without giving an example of one.
PRIVATE = {
    "email address": r"(?<![A-Za-z0-9._%+-])(?!noreply@anthropic\.com\b)[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com\b)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}",
    "home folder path": r"(?:/Users|/home)/[A-Za-z0-9._-]+|[A-Z]:\\Users\\|~/[A-Za-z.]|/private/(?:var|tmp)\b",
    "run or session id": r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b|\bsession_[A-Za-z0-9]{8,}",
    "shared chat link": r"(?:claude\.ai|chatgpt\.com|gemini\.google\.com)/(?:share|chat|c|app)/\w",
    "time zone": r"\b(?:Africa|America|Asia|Atlantic|Australia|Europe|Indian|Pacific)/[A-Z][a-z]|\b(?:UTC|GMT)[+-]\d",
    "secret": r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,})|-----BEGIN [A-Z ]*PRIVATE KEY-----",
}
# The terms of these sites restrict republishing, so their names may not share a line with a
# number, apart from versions, dates and the number of a list item. This looks at single lines
# only. The reviewer checks for tables that span lines.
HARMLESS_NUMBER = re.compile(r"^\s*\d+\. |(?<=FrontierCode )2\.0(?!\d|\s*%)|\b(?:GPT-6(?:\.\d)?|Gemini 4(?= [A-Z])|Gemini 3\.\d|(?:Opus |Sonnet |Haiku |Fable |Astra |Sol |Luna |Terra |DeepSeek V)\d\.\d)(?!\d|\.\d|[\s-]*(?:%|percent|points?\b|pts?\b))|\b20\d\d-\d\d-\d\d\b", re.I)
NO_REPUBLISH = re.compile(r"(?=.*(?:artificial[\s-]?analysis|\bAA[- ](?:index|omniscience|briefcase|lcr)|intelligence index|coding agent index|frontier[\s-]?code|\bcognition\b))(?=.*\d)", re.I)

COLUMNS = {
    "verdicts.csv": ["run", "pull_request", "item", "severity", "scorer", "verdict"],
    "planted.csv": ["run", "case", "scorer", "result"],
    "costs.csv": ["run", "pull_request", "cost_usd"],
}
RUNS = {
    "astra-r3": "GPT-6.3 Astra",
    "neon-r1": "Neon, round 1",
    "neon-r2": "Neon, round 2",
    "neon-r4": "Neon, round 4",
    "neon-new": "Neon, new run",
    "opus-1": "Opus 5.6, run 1",
    "opus-2": "Opus 5.6, run 2",
    "fable-1": "Fable 5.2",
}
# Opus 5.6 at each effort level. The first two runs also appear in RUNS.
EFFORT = {
    "opus-medium-1": ("`medium`", "Run 1"), "opus-medium-2": ("`medium`", "Run 2"),
    "opus-1": ("`high`", "Run 1"), "opus-2": ("`high`", "Run 2"), "opus-high-3": ("`high`", "Run 3"),
    "opus-xhigh-1": ("`xhigh`", "Run 1"), "opus-xhigh-2": ("`xhigh`", "Run 2"),
    "opus-max-1": ("`max`", "Run 1"), "opus-max-2": ("`max`", "Run 2"),
}
# What the data must contain, declared here so that a missing or moved row cannot go unnoticed.
SCORERS = {
    "astra-r3": {"published"}, "neon-r1": {"published"}, "neon-r2": {"published"},
    "neon-r4": {"published", "Neon"}, "neon-new": {"Sonnet 5.5", "Astra 6.3"},
    "opus-1": {"Sonnet 5.5", "Neon", "Astra 6.3"}, "opus-2": {"Sonnet 5.5", "Neon", "Astra 6.3"},
    "fable-1": {"Neon", "Opus 5.6"},
    **{run: {"Sonnet 5.5", "Opus 5.6"} for run in EFFORT if run not in RUNS},
}
ITEMS = {
    "103": "B1 B2 B3 B4", "105": "B1 B2 B3 B4 B5 B6", "106": "B1 B2 B3 B4 M5 M6 M7 M8 M9",
    "112": "B1 B2 B3 B4 M5 M6 M7 M8", "113": "B1 B2 B3 B4 B5 B6 B7 M8 M9", "114": "B1 B2 B3 M4",
}
KEYS = {(pr, item) for pr, items in ITEMS.items() for item in items.split()}
LATER_FAULTS = {"P1", "P2", "P3", "P4", "control"}
PLANTED = {"astra-r3": LATER_FAULTS, "neon-r1": {"E1", "E2", "E3", "E4", "control"},
           "neon-r4": LATER_FAULTS, "neon-new": LATER_FAULTS, "opus-1": LATER_FAULTS,
           "fable-1": LATER_FAULTS, "opus-medium-1": LATER_FAULTS, "opus-xhigh-1": LATER_FAULTS,
           "opus-max-1": LATER_FAULTS}
# The published data as it was reviewed (SHA-256). A finished measurement does not change, so an edit
# must be a decision: recheck the text of the note, then put the new value here in the same change.
DATA = {
    "data/builder-benchmark/runs.csv": "7cff47d9eba11ebd6e49cbe0dc604c72a128eb948c77cc0ceebd07c03d95d3c2",
    "data/review-replay/costs.csv": "4a089d136530ad793bb0be84352673a02828534eedf6ed423296dcb8138ffd70",
    "data/review-replay/planted.csv": "267b508f1c9d6554611ffb4a489f17659f3c2e9ae3af4be25f5ab6f720e0e4f4",
    "data/review-replay/verdicts.csv": "8141a8e3d3c961485f5f9bc9bae25df0531fb597cb50fd0d2282a2abb5057a1c",
}
# The builder benchmark: which runs its data must hold, and the short names used in its note.
BUILDERS = {"Claude Opus 5.6": "Opus 5.6", "Claude Sonnet 5.6": "Sonnet 5.6", "Claude Haiku 5.5": "Haiku 5.5",
            "DeepSeek V4.1 Flash": "DeepSeek V4.1 Flash", "Hy4 Flash": "Hy4 Flash", "SubQ Savant 1.4": "SubQ Savant 1.4"}
PUBLIC_TASKS = ("pydantic-ai", "any-llm", "deepagents")
UNPRICED = "run-checker"  # its price is left out for every model, because two runs have no token count
NO_COST = {("Claude Sonnet 5.6", "brief", UNPRICED), ("Claude Haiku 5.5", "brief", UNPRICED)}
HIDDEN_TESTS = {"pydantic-ai": 10, "any-llm": 7, "deepagents": 10, UNPRICED: 62, "link-scanner": 114, "text-cleanup": 44}
FAIR_TESTS = {"pydantic-ai": 4, "deepagents": 5}
REAL_CLIENT = {"any-llm": 4}
TIME_LIMIT = 60  # minutes
BUILDER_RUNS = {(m, p, t) for m in BUILDERS for p, tasks in (("brief", HIDDEN_TESTS), ("issue", PUBLIC_TASKS)) for t in tasks}
BUILDER_NOTE = "notes/2026-12-24-builder-models.md"
BUILDER_COLUMNS = ["model", "prompt", "task", "hidden_passed", "hidden_total", "fair_passed", "fair_total",
                   "real_client_passed", "minutes", "time_limit_reached", "cost_usd"]
# Known blockers that only some scorers credited. Prose counts leave them out and tables show a range.
DISPUTED = {("opus-max-1", "114", "B3")}
NOTE = "notes/2026-12-22-code-review-replay.md"
CREDITED = {"full", "partial"}


# --- scores ---------------------------------------------------------------

def read_rows(root, name):
    with open(root / "data" / "review-replay" / name, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if reader.fieldnames != COLUMNS[name]:
        raise ValueError(f"{name}: the columns must be {', '.join(COLUMNS[name])}")
    # Errors about data give the line and never the value, because a wrong value could be a private one.
    for number, row in enumerate(rows, 2):
        if None in row or None in row.values():
            raise ValueError(f"{name}:{number}: wrong number of columns")
    return rows


def load_scores(root=ROOT):
    """Return {run: {scorer: {(pull request, item): verdict}}} and the planted-fault rows."""
    scores = defaultdict(lambda: defaultdict(dict))
    for number, row in enumerate(read_rows(root, "verdicts.csv"), 2):
        key = (row["pull_request"], row["item"])
        if key in scores[row["run"]][row["scorer"]]:
            raise ValueError(f"verdicts.csv:{number}: duplicate verdict")
        if row["severity"] != {"B": "blocker", "M": "major"}.get(row["item"][:1]):
            raise ValueError(f"verdicts.csv:{number}: severity does not match the item")
        scores[row["run"]][row["scorer"]][key] = row["verdict"]
    return scores, read_rows(root, "planted.csv")


def load_costs(root=ROOT):
    """Return {run: {pull request: cost in US dollars}}."""
    costs = defaultdict(dict)
    for number, row in enumerate(read_rows(root, "costs.csv"), 2):
        if row["pull_request"] in costs[row["run"]] or not re.fullmatch(r"\d+\.\d\d", row["cost_usd"]):
            raise ValueError(f"costs.csv:{number}: duplicate or malformed cost")
        costs[row["run"]][row["pull_request"]] = Decimal(row["cost_usd"])
    if {run: set(prs) for run, prs in costs.items()} != {run: set(ITEMS) for run in EFFORT}:
        raise ValueError("costs.csv: does not list each effort run and pull request exactly once")
    return costs


def spread(values):
    low, high = min(values), max(values)
    return str(low) if low == high else f"{low}–{high}"


def as_expected(scores, planted):
    """Compare the data files with the runs, scorers, defects and cases declared above."""
    if unknown := set(scores) - set(SCORERS):
        return [f"verdicts.csv: {len(unknown)} unknown run names"]
    errors = []
    for run in sorted(SCORERS):
        if set(scores.get(run, {})) != SCORERS.get(run, set()):
            errors.append(f"verdicts.csv: {run} does not have the expected scorers")
        for items in scores.get(run, {}).values():
            if set(items) != KEYS:
                errors.append(f"verdicts.csv: a scorer of {run} does not cover exactly the known defects")
            if set(items.values()) - {"full", "partial", "minor", "missed"}:
                errors.append(f"verdicts.csv: unknown verdict in {run}")
        # The tables and sentences assume that scorers agree on which blockers were credited, except those declared.
        credited = [{k for k, v in s.items() if k[1][0] == "B" and v in CREDITED} for s in scores.get(run, {}).values()]
        disputed = set.union(*credited) - set.intersection(*credited) if credited else set()
        if disputed != {(pr, item) for r, pr, item in DISPUTED if r == run}:
            errors.append(f"verdicts.csv: scorers of {run} disagree on which blockers were credited")
    wanted = sorted((run, scorer, case) for run, cases in PLANTED.items() for scorer in SCORERS[run] for case in cases)
    if sorted((r["run"], r["scorer"], r["case"]) for r in planted) != wanted:
        errors.append("planted.csv: does not list each expected run, scorer and case exactly once")
    for number, row in enumerate(planted, 2):
        if row["result"] not in ({"pass", "fail"} if row["case"] == "control" else {"caught", "minor", "missed"}):
            errors.append(f"planted.csv:{number}: unknown result")
    return errors


def count(by_scorer, kind, verdicts):
    return spread([sum(v in verdicts for (_, item), v in s.items() if item[0] == kind)
                   for s in by_scorer.values()])


def blockers(by_scorer, verdicts):
    """Known blockers that every scorer of a run gave one of these verdicts."""
    per = [{k for k, v in s.items() if k[1][0] == "B" and v in verdicts} for s in by_scorer.values()]
    return set.intersection(*per)


def planted_cell(planted, run, control):
    rows = [r for r in planted if r["run"] == run and (r["case"] == "control") == control]
    if not rows:
        return "Not run"
    if control:
        return "Pass" if all(r["result"] == "pass" for r in rows) else "Fail"
    per = defaultdict(int)
    for r in rows:
        per[r["scorer"]] += r["result"] == "caught"
    return spread(list(per.values()))


def effort_table(scores, planted, costs):
    lines = ["| Effort | Run | Blockers, full (of 28) | Blockers, full or partial | Blockers rated only minor | Majors, full or partial (of 12) | Planted faults caught (of 4) | Clean change | Cost of the six pull requests |",
             "|---|---|---:|---:|---:|---:|---:|---|---:|"]
    for run, (effort, name) in EFFORT.items():
        s = scores[run]
        lines.append(f"| {effort} | {name} | {count(s, 'B', {'full'})} | {count(s, 'B', CREDITED)} | {count(s, 'B', {'minor'})} "
                     f"| {count(s, 'M', CREDITED)} | {planted_cell(planted, run, False)} | {planted_cell(planted, run, True)} "
                     f"| ${sum(costs[run].values()):.2f} |")
    return "\n".join(lines)


def tables(scores, planted, costs):
    result = ["| Reviewer | Blockers, full (of 28) | Blockers, full or partial | Blockers rated only minor | Majors, full (of 12) | Majors, full or partial | Planted faults caught (of 4) | Clean change |",
              "|---|---:|---:|---:|---:|---:|---:|---|"]
    for run, name in RUNS.items():
        s = scores[run]
        result.append(f"| {name} | {count(s, 'B', {'full'})} | {count(s, 'B', CREDITED)} | {count(s, 'B', {'minor'})} "
                      f"| {count(s, 'M', {'full'})} | {count(s, 'M', CREDITED)} "
                      f"| {planted_cell(planted, run, False)} | {planted_cell(planted, run, True)} |")
    prs = sorted({k[0] for k in scores["astra-r3"]["published"]}, key=int)
    cases = ["| Pull request | Known blockers | " + " | ".join(RUNS.values()) + " |",
             "|---|---:|" + "---:|" * len(RUNS)]
    for pr in prs:
        total = sum(k[0] == pr and k[1][0] == "B" for k in scores["astra-r3"]["published"])
        cells = [str(sum(k[0] == pr for k in blockers(scores[run], CREDITED))) for run in RUNS]
        cases.append(f"| [#{pr}](https://github.com/locnqd/workcharter/pull/{pr}) | {total} | " + " | ".join(cells) + " |")
    return {"results": "\n".join(result), "cases": "\n".join(cases), "effort": effort_table(scores, planted, costs)}


def numbers(scores, planted, costs):
    """Every score quoted in prose, computed from the data."""
    hit = {run: blockers(scores[run], CREDITED) for run in {**RUNS, **EFFORT}}
    low = {run: blockers(scores[run], {"minor"}) for run in {**RUNS, **EFFORT}}
    astra, opus = hit["astra-r3"], [hit["opus-1"], hit["opus-2"]]
    neon = [hit[run] for run in RUNS if run.startswith("neon")]
    others, fable = set.union(*opus, *neon), hit["fable-1"]
    at_max = [hit["opus-max-1"], hit["opus-max-2"]]
    below = [hit[run] for run in EFFORT if not run.startswith("opus-max")]
    high = [run for run, (effort, _) in EFFORT.items() if effort == "`high`"]
    cost = {effort: [sum(costs[run].values()) for run, (e, _) in EFFORT.items() if e == effort]
            for effort, _ in EFFORT.values()}
    mean = {effort: sum(c) / len(c) for effort, c in cost.items()}
    dollars = sorted(cost["`max`"])
    max_totals = [sum(k[1][0] == "B" and v in CREDITED for k, v in s.items())
                  for run in ("opus-max-1", "opus-max-2") for s in scores[run].values()]
    p1 = {run: "/".join(sorted({r["result"] for r in planted if r["run"] == run and r["case"] == "P1"})) for run in EFFORT}
    late = [sum(k[0] in {"112", "113", "114"} for k in s) for s in at_max + below]
    n = {run.replace("-", ""): len(v) for run, v in hit.items()}
    n.update({run.replace("-", "") + "low": len(v) for run, v in low.items()})
    n.update({run.replace("-", "") + "_113": sum(k[0] == "113" for k in v) for run, v in hit.items()})
    n.update({
        "neon_min": min(map(len, neon)), "neon_max": max(map(len, neon)),
        "neon_all": len(set.intersection(*neon)), "neon_any": len(set.union(*neon)),
        "opus_both": len(set.intersection(*opus)), "opus_any": len(set.union(*opus)),
        "opus_nothing": 28 - len(set.union(*opus, low["opus-1"], low["opus-2"])),
        "below_min": min(map(len, below)), "below_max": max(map(len, below)),
        "below_any": len(set.union(*below)), "max_any": len(set.union(*at_max)),
        "max_both": len(set.intersection(*at_max)), "max_new": len(set.union(*at_max) - set.union(*below)),
        "shared": len(set.union(*below) & set.union(*at_max)),
        "high_any": len(set.union(*(hit[run] for run in high))), "high_cost": sum(cost["`high`"]),
        "late_max1": late[0], "late_max2": late[1], "late_min": min(late[2:]), "late_max": max(late[2:]),
        "gap": min(map(len, at_max)) - max(map(len, below)), "below_spread": max(map(len, below)) - min(map(len, below)),
        "max_low": min(max_totals), "max_high": max(max_totals),
        "max_from": round(dollars[0]), "max_to": round(dollars[-1]),
        "p1_medium": p1["opus-medium-1"], "p1_xhigh": p1["opus-xhigh-1"], "p1_max": p1["opus-max-1"], "p1_high": p1["opus-1"],
        "max_astra": len(set.union(*at_max) - astra), "effort_new": len(set.union(*hit.values()) - (others | astra | fable)),
        "ratio_medium": f"{mean['`medium`'] / mean['`high`']:.1f}", "ratio_xhigh": f"{mean['`xhigh`'] / mean['`high`']:.1f}",
        "ratio_max": f"{mean['`max`'] / mean['`high`']:.0f}",
        "all_any": len(others | astra | fable), "fable_opus": len(fable & set.union(*opus)),
        "fable_added": len(fable - astra), "fable_new": len(fable - astra - others),
        "added": len(others - astra), "astra_missed": 28 - len(astra),
        "rescored_full": sum(v == "full" for (_, i), v in scores["neon-r4"]["Neon"].items() if i[0] == "B"),
        "published_full": sum(v == "full" for (_, i), v in scores["neon-r4"]["published"].items() if i[0] == "B"),
    })
    return n


# Sentences that quote a score. The check fails when one is missing or its number is wrong.
# Other numbers in the prose are not checked here, so a reviewer has to read them.
CLAIMS = {
    "README.md": [
        "Astra reported {astrar3} of 28 known blockers in the replay, compared with {neon_min} to {neon_max} in four Neon runs, {below_min} to {below_max} in seven Opus runs at `medium` to `xhigh` effort, {max_low} to {max_high} in two Opus runs at `max`, and {fable1} in one Fable run.",
    ],
    NOTE: [
        "GPT-6.3 Astra (Astra) reported {astrar3} of 28 known blockers in full or in part. Gemini 4 Neon (Neon) reported between {neon_min} and {neon_max} in four runs with different setups. Claude Opus 5.6 (Opus) reported {below_min} to {below_max} in seven runs at `medium`, `high` and `xhigh` effort, and {max_low} to {max_high} in two runs at `max`. Claude Fable 5.2 (Fable) reported {fable1} in one run.",
        "Opus rated {opus1low} known blockers minor in run 1 and {opus2low} in run 2.",
        "**Opus gave similar results in runs 1 and 2.** It was credited {opus_both} blockers both times and {opus_any} in at least one run.",
        "**Neon varied more.** It was credited {neon_all} blockers in all four runs and {neon_any} in at least one.",
        "For {opus_nothing} of the 28 blockers, neither run 1 nor run 2 of Opus reported a matching finding at any severity.",
        "The six Neon and Opus runs together reported {added} of the {astra_missed} blockers that Astra missed.",
        "It was credited {fable1} blockers, and at least one Opus run was credited with {fable_opus} of them. It rated {fable1low} others only minor.",
        "The new Neon run rated {neonnewlow} minor, and Fable rated {fable1low}.",
        "Fable reported {fable_added} of those {added} and {fable_new} that all other runs missed.",
        "All eight runs together reach {all_any} of 28.",
        "The seven runs from `medium` to `xhigh` were credited {below_min} to {below_max} blockers. The two `max` runs were credited {max_low} to {max_high}.",
        "Together the `max` runs were credited {max_any} different blockers, and the seven other runs {below_any}. The `max` runs were credited {shared} of these and {max_new} more. Only {max_both} were credited in both `max` runs.",
        "On 112, 113 and 114 together, the `max` runs were credited {late_max1} and {late_max2} blockers, and the other runs {late_min} to {late_max}.",
        "The two `max` runs rated {opusmax1low} and {opusmax2low} known blockers only minor.",
        "On the six pull requests, `medium` cost about {ratio_medium} times as much as `high`, `xhigh` about {ratio_xhigh} times and `max` about {ratio_max} times.",
        "The three `high` runs together were credited {high_any} different blockers for ${high_cost}.",
        "`max` reported more in both runs, at about {ratio_max} times the cost of `high`.",
        "The seven runs below `max` differ by no more than {below_spread} blockers",
        "the lower `max` result is {gap} blockers above the best other run.",
        "One `max` run was credited {max_low} or {max_high} for ${max_from} to ${max_to}.",
        "Results for this fault: {p1_medium} at `medium`, {p1_high} at `high`, {p1_xhigh} at `xhigh` and {p1_max} at `max`.",
        "The two `max` runs reported {max_astra} of the {astra_missed} blockers that Astra missed.",
        "The seven new Opus runs add {effort_new} blockers to the {all_any} of 28 that the eight other runs reached together.",
        "Astra searched the web there and was credited {astrar3_113} of 7. Neon was credited {neonr1_113} in round 1, when it also had clues from the task description, and {neonr2_113} in rounds 2 and 4, where it reported having no web access. In its new run it checked papers online and was credited {neonnew_113}. Opus runs 1 and 2 read the cited paper abstracts online, and were credited {opus1_113} and {opus2_113}. Fable checked papers and other sources online and was credited {fable1_113}.",
        "Neon also scored its own round 4 run without being told whose it was. It credited the same {neonr4} blockers, but gave full credit to {rescored_full} instead of {published_full}.",
    ],
    "notes/2026-12-22-choosing-a-model.md": [
        "Astra reported {astrar3} of 28 known blockers, compared with {neon_min} to {neon_max} in four Neon runs, {below_min} to {below_max} in seven Opus runs at `medium` to `xhigh` effort, {max_low} to {max_high} in two Opus runs at `max`, and {fable1} in one Claude Fable 5.2 run.",
        "The `max` runs of Opus cost about {ratio_max} times as much as its `high` runs.",
        "In its first two `high` runs Opus rated {opus1low} and {opus2low} known blockers as minor, and Fable rated {fable1low}.",
    ],
}


def contains(body, sentence):
    """True if the sentence appears whole, without another model version right before it or a
    longer number at its end. A sentence that starts with "Astra" may give its full name."""
    full_name = r"(?<![\w.-])GPT-6\.3 |" if sentence.startswith("Astra ") else ""
    return re.search(rf"(?:{full_name}(?<![\w.-])(?<!\d )){re.escape(sentence)}(?!\w)", body) is not None


def check_scores(root=ROOT, write=False):
    errors = []
    try:
        scores, planted = load_scores(root)
        costs = load_costs(root)
    except ValueError as error:
        return [f"data/review-replay: {error}"]
    errors += as_expected(scores, planted)
    if errors:
        return errors
    note = root / NOTE
    text = note.read_text(encoding="utf-8")
    for name, table in tables(scores, planted, costs).items():
        block = re.compile(rf"(<!-- generated:{name} -->\n).*?(<!-- end -->)", re.S)
        found = block.search(text)
        wanted = f"<!-- generated:{name} -->\n{table}\n<!-- end -->"
        if not found:
            errors.append(f"{NOTE}: no generated:{name} block")
        elif found[0] != wanted:
            if write:
                text = block.sub(lambda _: wanted, text)
            else:
                errors.append(f"{NOTE}: table '{name}' does not match the data, run with --write")
    if write:
        note.write_text(text, encoding="utf-8")
    values = numbers(scores, planted, costs)
    for file, claims in CLAIMS.items():
        body = " ".join((root / file).read_text(encoding="utf-8").split())
        for claim in claims:
            if not contains(body, claim.format(**values)):
                errors.append(f"{file}: missing or wrong score, expected \"{claim.format(**values)}\"")
    return errors


def check_data(root=ROOT):
    """No data file was changed, added or lost without its fingerprint above."""
    found = {str(p.relative_to(root).as_posix()): hashlib.sha256(p.read_bytes()).hexdigest() for p in (root / "data").rglob("*.csv")}
    return [f"{name}: differs from the reviewed data, see DATA in scripts/check.py"
            for name in sorted(set(DATA) | set(found)) if DATA.get(name) != found.get(name)]


# --- builder benchmark ----------------------------------------------------

def rounded(value, places="1"):
    return str(value.quantize(Decimal(places), ROUND_HALF_UP))


def builder_blocks(rows):
    """The two generated tables and the sentences that quote them."""
    def of(model, prompt, tasks=None):
        return [r for r in rows if r["model"] == model and r["prompt"] == prompt and (tasks is None or r["task"] in tasks)]

    def total(runs, column):
        return sum((Decimal(r[column]) for r in runs if r[column]), Decimal(0))

    def minutes(runs):
        limit = any(r["time_limit_reached"] == "yes" for r in runs)
        return ("at least " if limit else "") + rounded(total(runs, "minutes"))

    def price(runs):
        return total([r for r in runs if r["task"] != UNPRICED], "cost_usd")

    brief = ["| Model | Hidden tests passed, of 247 | Minutes, six tasks | List price, five tasks | any-llm with the real client, of 4 |",
             "|---|---:|---:|---:|---:|"]
    public = ["| Model | Fair hidden tests, of 9 | any-llm with the real client, of 4 | Minutes | List price |",
              "|---|---:|---:|---:|---:|"]
    for model, short in BUILDERS.items():
        runs = of(model, "brief")
        brief.append(f"| {short} | {total(runs, 'hidden_passed')} | {minutes(runs)} | ${rounded(price(runs), '0.01')} | {total(runs, 'real_client_passed')} |")
        two = [of(model, "issue"), of(model, "brief", PUBLIC_TASKS)]
        cells = [" / ".join(cell(r) for r in two) for cell in
                 (lambda r: str(total(r, "fair_passed")), lambda r: str(total(r, "real_client_passed")), minutes,
                  lambda r: "$" + rounded(price(r), "0.01"))]
        public.append(f"| {short} | " + " | ".join(cells) + " |")
    opus, sonnet = "Claude Opus 5.6", "Claude Sonnet 5.6"
    ratio = {p: rounded(100 * price(of(sonnet, p)) / price(of(opus, p))) for p in ("brief", "issue")}
    lowest = min(total(of(m, "brief"), "hidden_passed") for m in BUILDERS)
    claims = [f"each model passed at least {lowest} of 247 hidden tests",
              f"for {ratio['brief']}% of the list price of Opus over five tasks, and for {ratio['issue']}% over the three tasks with the issue text alone"]
    issue = {m: of(m, "issue", {"any-llm"})[0]["hidden_passed"] for m in BUILDERS}
    others = [total(of(m, "brief"), "hidden_passed") for m in ("DeepSeek V4.1 Flash", "Hy4 Flash", "SubQ Savant 1.4")]
    claims += [f"by Haiku and Sonnet passed {issue['Claude Haiku 5.5']} and {issue[sonnet]} of these 7 tests",
               f"SubQ Savant 1.4 passed {min(others)} to {max(others)} of the 247 tests",
               f"it finished the six tasks in {minutes(of(opus, 'brief'))} minutes. Sonnet worked for {minutes(of(sonnet, 'brief'))} and was stopped"]
    return {"brief": "\n".join(brief), "public": "\n".join(public)}, claims


def valid_builder_row(r):
    """True if every value of a run is possible for its task."""
    def passed(value, tests):
        return value == "" if tests is None else re.fullmatch(r"[0-9]+", value) and int(value) <= tests

    task = r["task"]
    hidden, fair = HIDDEN_TESTS[task], FAIR_TESTS.get(task)
    if not re.fullmatch(r"\d+\.\d\d", r["minutes"]):
        return False
    stopped = Decimal(r["minutes"]) >= TIME_LIMIT
    priced = re.fullmatch(r"\d+\.\d{6}", r["cost_usd"]) and Decimal(r["cost_usd"]) > 0
    return bool(r["hidden_total"] == str(hidden) and passed(r["hidden_passed"], hidden)
                and r["fair_total"] == str(fair or "") and passed(r["fair_passed"], fair)
                and passed(r["real_client_passed"], REAL_CLIENT.get(task))
                and 0 < Decimal(r["minutes"]) <= TIME_LIMIT and r["time_limit_reached"] == ("yes" if stopped else "no")
                # Fair tests are hidden tests too, so neither their passes nor their failures can exceed those.
                and (fair is None or 0 <= int(r["hidden_passed"]) - int(r["fair_passed"]) <= hidden - fair)
                and (r["cost_usd"] == "" if (r["model"], r["prompt"], task) in NO_COST else priced))


def check_builders(root=ROOT, write=False):
    path = root / "data" / "builder-benchmark" / "runs.csv"
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if reader.fieldnames != BUILDER_COLUMNS or any(None in r or None in r.values() for r in rows):
        return ["builder-benchmark/runs.csv: wrong columns"]
    if sorted((r["model"], r["prompt"], r["task"]) for r in rows) != sorted(BUILDER_RUNS):
        return ["builder-benchmark/runs.csv: does not list each expected run exactly once"]
    # The line number only, because a wrong value could be a private one.
    if bad := [number for number, r in enumerate(rows, 2) if not valid_builder_row(r)]:
        return [f"builder-benchmark/runs.csv:{number}: impossible or misplaced value" for number in bad]
    tables, claims = builder_blocks(rows)
    note, errors = root / BUILDER_NOTE, []
    text = note.read_text(encoding="utf-8")
    for name, table in tables.items():
        block = re.compile(rf"<!-- generated:{name} -->\n.*?<!-- end -->", re.S)
        wanted = f"<!-- generated:{name} -->\n{table}\n<!-- end -->"
        found = block.search(text)
        if found and write:
            text = block.sub(lambda _: wanted, text)
        elif not found or found[0] != wanted:
            errors.append(f"{BUILDER_NOTE}: table '{name}' does not match the data, run with --write")
    if write:
        note.write_text(text, encoding="utf-8")
    body = " ".join(text.split())
    return errors + [f"{BUILDER_NOTE}: missing or wrong figure, expected \"{c}\"" for c in claims
                     if not re.search(re.escape(c) + r"(?![\d%]|[.,]\d)", body)]


# --- text -----------------------------------------------------------------

def parse_front_matter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    pairs = (line.partition(":") for line in match[1].splitlines() if line.strip())
    return {key.strip(): value.strip().strip('"') for key, _, value in pairs}


def as_date(value):
    try:
        return dt.date.fromisoformat(value or "")
    except ValueError:
        return None


def check_note(name, text, today):
    meta = parse_front_matter(text)
    if meta is None:
        return [f"{name}: no front matter"]
    errors = [f"{name}: front matter has no '{key}'" for key in FRONT_MATTER if not meta.get(key)]
    if meta.get("kind") not in STATUSES:
        errors.append(f"{name}: kind must be one of {sorted(STATUSES)}")
    elif meta.get("status") not in STATUSES[meta["kind"]]:
        errors.append(f"{name}: status must be one of {sorted(STATUSES[meta['kind']])}")
    if meta.get("confidence") not in CONFIDENCE:
        errors.append(f"{name}: confidence must be one of {sorted(CONFIDENCE)}")
    date, checked = as_date(meta.get("date")), as_date(meta.get("checked"))
    if not date or not checked:
        errors.append(f"{name}: date and checked must be YYYY-MM-DD")
    elif not date <= checked <= today + dt.timedelta(days=1):
        errors.append(f"{name}: 'checked' is before 'date' or in the future")
    elif meta.get("kind") != "measurement" and (today - checked).days > MAX_AGE_DAYS and meta.get("status") == "active":
        errors.append(f"{name}: not checked for more than {MAX_AGE_DAYS} days, recheck it or set status to possibly-outdated")
    for heading in ("Question", "Answer", "Evidence", "Gaps and risks"):
        if f"\n## {heading}\n" not in text:
            errors.append(f"{name}: no '## {heading}' section")
    return errors


def check_task_table(text, today, root=None):
    block = re.search(r"<!-- task-table -->\n(.*?)<!-- end -->", text, re.S)
    if not block:
        return ["README.md: no task-table block"]
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in block[1].strip().splitlines()[2:]]
    errors = [] if len(rows) >= 4 else ["README.md: the task table needs at least four rows"]
    for row in rows:
        if len(row) != 5:
            errors.append(f"README.md: row '{row[0]}' needs five columns")
            continue
        task, model, confidence, checked, evidence = row
        if not task or not model:
            errors.append("README.md: a row has an empty task or model")
        if confidence.lower() not in CONFIDENCE:
            errors.append(f"README.md: row '{task}' has no confidence")
        if "](" not in evidence:
            errors.append(f"README.md: row '{task}' has no evidence link")
        date = as_date(checked[:10])
        if not date:
            errors.append(f"README.md: row '{task}' has no check date")
        elif date > today + dt.timedelta(days=1):
            errors.append(f"README.md: row '{task}' has a check date in the future")
        elif (today - date).days > MAX_AGE_DAYS and "possibly outdated" not in checked:
            errors.append(f"README.md: row '{task}' is older than {MAX_AGE_DAYS} days, recheck it or add 'possibly outdated'")
        note = root and re.search(r"\]\((notes/[^)#]+)", evidence)
        if note and (root / note[1]).exists():
            meta = parse_front_matter((root / note[1]).read_text(encoding="utf-8")) or {}
            # A row is an answer and keeps its own date when it rests on a measurement.
            if meta.get("kind") != "measurement" and meta.get("checked") != checked[:10]:
                errors.append(f"README.md: row '{task}' and {note[1]} have different check dates")
            if meta.get("status") != "active" and "possibly outdated" not in checked:
                errors.append(f"README.md: row '{task}' links to a note that is not active, add 'possibly outdated'")
    return errors


def check_kinds(readme, kinds):
    """Every note stands once in the README, under the heading of its kind. Without this, an answer
    that is marked as a measurement would never be reported as too old."""
    errors, listed = [], []
    for heading, kind in (("Current answers", "answer"), ("Measurements", "measurement")):
        section = re.search(rf"^### {heading}\n(.*?)(?=^#|\Z)", readme, re.S | re.M)
        names = [n for n in (posixpath.normpath(link.partition("#")[0]) for link in links(section[1])) if n.startswith("notes/")] if section else []
        errors += [f"README.md: {n} stands under '{heading}' but is not of kind '{kind}'" for n in names if kinds.get(n) != kind]
        listed += names
    if sorted(listed) != sorted(kinds):
        errors.append("README.md: does not list each note exactly once")
    return errors


def slugs(text):
    """GitHub heading anchors."""
    found, body = set(), re.sub(r"```.*?```", "", text, flags=re.S)
    for heading in re.findall(r"^#{1,6} (.+)$", body, re.M):
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).lower()
        found.add(re.sub(r"[^\w\- ]", "", plain).strip().replace(" ", "-"))
    return found


def links(text):
    body = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
    return re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+[^)]*)?\)", body)


def check_links(path, text, root):
    errors = []
    if re.search(r"^[ >*+-]*\[[^\]]+\]:", re.sub(r"```.*?```", "", text, flags=re.S), re.M):
        errors.append(f"{path.relative_to(root)}: write links as [text](target), the checks do not follow other forms")
    for link in links(text):
        if re.match(r"[a-z]+:", link):
            continue
        target, _, anchor = link.partition("#")
        file = (path.parent / target).resolve() if target else path
        if not file.exists() or not file.is_relative_to(root):
            errors.append(f"{path.relative_to(root)}: broken link {link}")
        elif anchor and file.suffix == ".md" and anchor not in slugs(file.read_text(encoding="utf-8")):
            errors.append(f"{path.relative_to(root)}: no heading for {link}")
    return errors


def private_patterns(root=ROOT):
    patterns = {name: re.compile(p) for name, p in PRIVATE.items()}
    extra = root / ".private-patterns"
    if extra.exists():
        for number, line in enumerate(extra.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip() and not line.startswith("#"):
                patterns[f"local pattern {number}"] = re.compile(line.strip(), re.I)
    return patterns


def redact(message, patterns):
    """Messages end up in public logs. One that holds a private detail is left out as a whole, because
    the rest of a path or an address can give it away too."""
    kinds = [kind for kind, pattern in patterns.items() if pattern.search(message) or pattern.search(urllib.parse.unquote(message))]
    return f"[a message was left out, it contains: {', '.join(kinds)}]" if kinds else message


def check_private(name, text, patterns):
    """Report the kind and the line, never the matched text."""
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        errors += [f"{name}:{number}: {kind}" for kind, p in patterns.items()
                   if p.search(line) or p.search(urllib.parse.unquote(line))]
        if name.endswith((".md", ".csv", " message")) and NO_REPUBLISH.match(HARMLESS_NUMBER.sub("", line)):
            errors.append(f"{name}:{number}: number beside a source that forbids republication")
    return errors


# --- git and web ----------------------------------------------------------

def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def tracked(root):
    """Tracked files plus new files that Git does not ignore."""
    names = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    return [root / n for n in names if n and (root / n).is_file()]


def check_history(root, patterns):
    errors = []
    allowed = re.compile(r"^(?:[\w.+\[\]-]+@users\.noreply\.github\.com|noreply@github\.com)$")
    for line in git(root, "log", "--all", "--format=%h %ad %cd %ae %ce", "--date=format:%z").splitlines():
        commit, authored, committed, *addresses = line.split(" ")
        if {authored, committed} != {"+0000"}:
            errors.append(f"commit {commit}: date shows a time zone, commit with TZ=UTC")
        errors += [f"commit {commit}: address is not a GitHub no-reply address" for a in addresses if not allowed.match(a)]
    for line in git(root, "for-each-ref", "refs/tags", "--format=%(refname:short) %(taggeremail:trim) %(taggerdate:format:%z)").splitlines():
        tag, *tagger = line.split()
        if tagger and (not allowed.match(tagger[0]) or tagger[-1] != "+0000"):
            errors.append(f"tag {tag}: use a GitHub no-reply address and TZ=UTC")
        errors += check_private(f"tag {tag} message", git(root, "for-each-ref", f"refs/tags/{tag}", "--format=%(contents)"), patterns)
    for commit in git(root, "rev-list", "--all").split():
        errors += check_private(f"commit {commit[:9]} message", git(root, "show", "-s", "--format=%B", commit), patterns)
    seen = set()
    for line in git(root, "rev-list", "--all", "--objects").splitlines():
        sha, _, name = line.partition(" ")
        if name:
            errors += check_private(f"history {sha[:9]} file name", name, patterns)
        if name and sha not in seen and git(root, "cat-file", "-t", sha).strip() == "blob":
            seen.add(sha)
            errors += check_private(f"history {sha[:9]} {name}", git(root, "cat-file", "blob", sha), patterns)
    return errors


def check_online(urls):
    """A blocked request is a warning, because many sites refuse automated checks."""
    errors = []
    for url in sorted(urls):
        request = urllib.request.Request(url.partition("#")[0], headers={"User-Agent": "Mozilla/5.0 (link check)"})
        try:
            urllib.request.urlopen(request, timeout=30).close()
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                errors.append(f"dead link ({error.code}): {url}")
            else:
                print(f"warning: {error.code} from {urllib.parse.urlsplit(url).hostname}")
        except OSError:
            print(f"warning: no answer from {urllib.parse.urlsplit(url).hostname}")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for flag in ("--history", "--online", "--write"):
        parser.add_argument(flag, action="store_true")
    args = parser.parse_args(argv)
    today, patterns, urls = dt.date.today(), private_patterns(), set()
    errors = check_data() + check_scores(write=args.write) + check_builders(write=args.write)
    notes = sorted((ROOT / "notes").glob("*.md"))
    if not notes:
        errors.append("notes: no notes found")
    for note in notes:
        errors += check_note(str(note.relative_to(ROOT)), note.read_text(encoding="utf-8"), today)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    errors += check_task_table(readme, today, ROOT)
    errors += check_kinds(readme, {f"notes/{n.name}": (parse_front_matter(n.read_text(encoding="utf-8")) or {}).get("kind") for n in notes})
    files = tracked(ROOT)
    for path in files:
        name = str(path.relative_to(ROOT))
        if path.suffix not in TEXT_SUFFIXES:
            errors.append(f"{name}: unexpected file type")
            continue
        text = path.read_text(encoding="utf-8")
        errors += check_private(name, text, patterns)
        if path.suffix == ".md":
            errors += check_links(path, text, ROOT)
            urls |= {u for u in links(text) if u.startswith("http")}
    if args.history:
        errors += check_history(ROOT, patterns)
    if args.online:
        errors += check_online({u for u in urls if redact(u, patterns) == u})
    for error in errors:
        print(redact(error, patterns))
    print(f"{len(files)} files checked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
