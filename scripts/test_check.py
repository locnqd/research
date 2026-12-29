"""Plant faults and confirm that check.py reports them."""
import contextlib
import datetime as dt
import io
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check

TODAY = dt.date(2027, 1, 1)
NOTE = """---
title: "T"
kind: answer
date: {date}
checked: {date}
status: {status}
confidence: low
summary: S
---
# T

## Question

## Answer

## Evidence

## Gaps and risks
"""
ROW = "| Task | Model | {confidence} | {checked} | [link](a.md) |\n"


def table(**change):
    good = {"confidence": "Low", "checked": "2026-12-22"}
    rows = ROW.format(**{**good, **change}) + ROW.format(**good) * 3
    return f"<!-- task-table -->\n|a|b|c|d|e|\n|-|-|-|-|-|\n{rows}<!-- end -->"


class PrivateDetails(unittest.TestCase):
    # Samples are joined at run time so that this file passes its own check.
    SAMPLES = {
        "email address": "someone" + "@" + "example.com",
        "home folder path": "/Us" + "ers/someone/notes",
        "run or session id": "-".join(["0a1b2c3d", "0000", "4000", "8000", "0123456789ab"]),
        "shared chat link": "https://claude" + ".ai/share/abc",
        "time zone": "Europe" + "/Paris",
        "secret": "gh" + "p_" + "a" * 36,
    }

    def test_every_kind_is_found_and_not_repeated(self):
        patterns = {k: re.compile(p) for k, p in check.PRIVATE.items()}
        self.assertEqual(set(self.SAMPLES), set(patterns))
        for kind, sample in self.SAMPLES.items():
            errors = check.check_private("n.md", f"text {sample} text", patterns)
            self.assertEqual(errors, [f"n.md:1: {kind}"])

    def test_messages_hide_private_details(self):
        patterns = {k: re.compile(p) for k, p in check.PRIVATE.items()}
        for sample in self.SAMPLES.values():
            message = check.redact(f"a.md: broken link x/{sample}/suffix.md", patterns)
            self.assertFalse(sample in message or "suffix" in message)
        self.assertEqual(check.redact("a.md: broken link b.md", patterns), "a.md: broken link b.md")

    def test_encoded_details_are_found(self):
        patterns = {k: re.compile(p) for k, p in check.PRIVATE.items()}
        link = "https://e.org/" + self.SAMPLES["email address"].replace("@", "%40")
        self.assertEqual(len(check.check_private("n.md", link, patterns)), 1)
        self.assertFalse("example" in check.redact(link, patterns))

    def test_warnings_name_only_the_host(self):
        problem = OSError(self.SAMPLES["home folder path"])
        with mock.patch("urllib.request.urlopen", side_effect=problem), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check.check_online({"https://e.org/some/page"}), [])
        self.assertEqual(out.getvalue(), "warning: no answer from e.org\n")

    def test_no_reply_addresses_pass(self):
        patterns = {k: re.compile(p) for k, p in check.PRIVATE.items()}
        for address in ("1+a" + "@users.noreply.github.com", "noreply" + "@anthropic.com"):
            self.assertEqual(check.check_private("n.md", f"By <{address}>", patterns), [])
        self.assertTrue(check.check_private("n.md", "someone" + "@anthropic.com", patterns))

    def test_other_paths_and_ids(self):
        patterns = {k: re.compile(p) for k, p in check.PRIVATE.items()}
        for text in ("~" + "/Work/x", "/private" + "/tmp/x", "session" + "_01AbCdEfGh"):
            self.assertEqual(len(check.check_private("n.md", text, patterns)), 1, text)

    def test_number_beside_a_restricted_source(self):
        name = "Artificial" + " Analysis"
        self.assertTrue(check.check_private("n.md", f"| {name} | 61.2 |", {}))
        self.assertTrue(check.check_private("n.md", f"{name} gives Opus 61 and Sonnet 58.", {}))
        self.assertTrue(check.check_private("n.md", f"{name} gives Astra 7.1 points.", {}))
        self.assertTrue(check.check_private("n.md", f"{name} gives Astra 7%.", {}))
        name2 = "Frontier" + "Code"
        self.assertTrue(check.check_private("n.md", f"On {name2} 2.0 Opus 5.6 scores 12.3%.", {}))
        self.assertTrue(check.check_private("n.md", f"Cognition gives Opus 5.6 a cost of $7.", {}))
        self.assertTrue(check.check_private("n.md", f"{name2} ranks: Opus 1, Sonnet 2.", {}))
        self.assertTrue(check.check_private("n.md", f"{name2} ranks: GPT 1, Gemini 4.", {}))
        self.assertTrue(check.check_private("commit abc message", f"{name2} gives 12%", {}))
        self.assertFalse(check.check_private("n.md", f"On {name2} 2.0, read on 2026-12-29, Opus 5.6 came first.", {}))
        self.assertFalse(check.check_private("n.md", f"We do not copy {name}.", {}))
        self.assertFalse(check.check_private("n.md", f"{name} lists GPT-6.3 Astra and Opus 5.6.", {}))
        self.assertFalse(check.check_private("n.md", f"On 2026-12-22 we left out Opus 5.6 from {name}.", {}))


class History(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.git("init", "-q")

    def git(self, *args, email="1+a@users.noreply.github.com", zone="UTC"):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=a", "-c", f"user.email={email}",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True,
                       env={**os.environ, "TZ": zone})

    def commit(self, text, message="m", **kw):
        (self.root / "a.md").write_text(text)
        self.git("add", "a.md")
        self.git("commit", "-qm", message, **kw)

    def errors(self):
        return check.check_history(self.root, check.private_patterns(self.root))

    def test_clean_history_passes(self):
        self.commit("fine")
        self.assertEqual(self.errors(), [])

    def test_deleted_secret_is_still_found(self):
        self.commit(PrivateDetails.SAMPLES["secret"])
        self.commit("fine")
        self.assertEqual(len(self.errors()), 1)

    def test_time_zone_is_found(self):
        self.commit("fine", zone="XXX-5")
        self.assertEqual(len(self.errors()), 1)

    def test_tag_with_a_personal_address_is_found(self):
        self.commit("fine")
        self.git("tag", "-a", "v1", "-m", "v1", email=PrivateDetails.SAMPLES["email address"])
        self.assertEqual(len(self.errors()), 1)

    def test_tag_message_and_file_name_are_searched(self):
        self.commit("fine")
        self.git("tag", "-a", "v1", "-m", PrivateDetails.SAMPLES["home folder path"])
        self.assertEqual(len(self.errors()), 1)
        self.git("mv", "a.md", PrivateDetails.SAMPLES["run or session id"] + ".md")
        self.git("commit", "-qm", "rename")
        self.assertEqual(len(self.errors()), 2)

    def test_personal_address_and_message(self):
        self.commit("fine", message=PrivateDetails.SAMPLES["home folder path"],
                    email=PrivateDetails.SAMPLES["email address"])
        self.assertEqual(len(self.errors()), 3)  # author, committer and message

    def test_local_patterns_apply(self):
        (self.root / ".private-patterns").write_text("# comment\nproject falcon\n")
        self.commit("About Project Falcon")
        self.assertEqual(len(self.errors()), 1)


class Text(unittest.TestCase):
    def test_note(self):
        good = NOTE.format(date="2026-12-22", status="active")
        self.assertEqual(check.check_note("n", good, TODAY), [])
        self.assertTrue(check.check_note("n", good.replace("## Answer", "## Other"), TODAY))
        self.assertTrue(check.check_note("n", good.replace("confidence: low", "confidence: sure"), TODAY))
        self.assertTrue(check.check_note("n", "# No front matter", TODAY))

    def test_old_note_must_be_marked(self):
        old = NOTE.format(date="2026-09-01", status="active")
        self.assertTrue(check.check_note("n", old, TODAY))
        self.assertEqual(check.check_note("n", old.replace("active", "possibly-outdated"), TODAY), [])

    def test_measurement_does_not_age(self):
        old = NOTE.format(date="2026-09-01", status="active").replace("kind: answer", "kind: measurement")
        self.assertEqual(check.check_note("n", old, TODAY), [])
        self.assertEqual(check.check_note("n", old.replace("active", "superseded"), TODAY), [])
        self.assertTrue(check.check_note("n", old.replace("active", "possibly-outdated"), TODAY))
        self.assertTrue(check.check_note("n", old.replace("kind: measurement", "kind: other"), TODAY))
        self.assertTrue(check.check_note("n", old.replace("kind: measurement\n", ""), TODAY))

    def test_task_table(self):
        self.assertEqual(check.check_task_table(table(), TODAY), [])
        self.assertTrue(check.check_task_table(table(confidence="Sure"), TODAY))
        self.assertTrue(check.check_task_table(table(checked="2026-09-01"), TODAY))
        self.assertEqual(check.check_task_table(table(checked="2026-09-01, possibly outdated"), TODAY), [])
        self.assertTrue(check.check_task_table(table(checked="2099-01-01"), TODAY))
        self.assertTrue(check.check_task_table(table().replace("| Model |", "| |", 1), TODAY))
        self.assertTrue(check.check_task_table("no table", TODAY))

    def test_table_date_must_match_the_note(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "notes").mkdir()
            note = root / "notes" / "a.md"
            text = table().replace("(a.md)", "(notes/a.md)")
            note.write_text(NOTE.format(date="2026-12-22", status="active"))
            self.assertEqual(check.check_task_table(text, TODAY, root), [])
            other_day = NOTE.format(date="2026-12-21", status="active")
            note.write_text(other_day.replace("kind: answer", "kind: measurement"))
            self.assertEqual(check.check_task_table(text, TODAY, root), [])
            note.write_text(other_day.replace("kind: answer", "kind: measurement").replace("active", "superseded"))
            self.assertTrue(check.check_task_table(text, TODAY, root))
            for change in ({"date": "2026-12-21", "status": "active"},
                           {"date": "2026-12-22", "status": "possibly-outdated"}):
                note.write_text(NOTE.format(**change))
                self.assertTrue(check.check_task_table(text, TODAY, root))

    def test_kind_must_fit_the_place_in_the_readme(self):
        readme = "### Current answers\n\n- **[A](notes/a.md).** x\n\n### Measurements\n\n- **[B](notes/b.md).** y\n\n## Other\n"
        good = {"notes/a.md": "answer", "notes/b.md": "measurement"}
        self.assertEqual(check.check_kinds(readme, good), [])
        self.assertTrue(check.check_kinds(readme, {**good, "notes/a.md": "measurement"}))
        self.assertTrue(check.check_kinds(readme, {**good, "notes/b.md": "answer"}))
        self.assertTrue(check.check_kinds(readme, {**good, "notes/c.md": "answer"}))
        self.assertTrue(check.check_kinds(readme.replace("### Measurements", "### Tests"), good))
        self.assertTrue(check.check_kinds(readme.replace(" x\n", " x\n- [B](notes/b.md#part)\n"), good))
        self.assertTrue(check.check_kinds(readme.replace(" x\n", " x\n- [B](./notes/b.md)\n"), good))
        self.assertTrue(check.check_kinds(readme.replace(" x\n", " x\n- [B](notes/b.md \"title\")\n"), good))

    def test_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "b.md").write_text("# One heading\n")
            page = root / "a.md"
            self.assertEqual(check.check_links(page, "[x](b.md#one-heading) [y](https://e.org)", root), [])
            self.assertTrue(check.check_links(page, "[x](missing.md)", root))
            self.assertTrue(check.check_links(page, "[x][y]\n\n[y]: b.md", root))
            self.assertTrue(check.check_links(page, "[x][y]\n\n> [y]: b.md", root))
            self.assertTrue(check.check_links(page, "[x](b.md#other)", root))
            self.assertTrue(check.check_links(page, "[x](../outside.md)", root))


class Scores(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()) / "copy"
        self.addCleanup(shutil.rmtree, self.root.parent)
        shutil.copytree(check.ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", ".private-patterns"))

    def replace(self, file, old, new):
        path = self.root / file
        text = path.read_text(encoding="utf-8")
        self.assertTrue(old in text, f"{file}: the sample to replace is missing")  # assertIn would print the file
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_published_scores_match(self):
        self.assertEqual(check.check_scores(self.root), [])

    def test_changed_verdict_is_found(self):
        self.replace("data/review-replay/verdicts.csv", "astra-r3,105,B1,blocker,published,full",
                     "astra-r3,105,B1,blocker,published,missed")
        self.assertTrue(check.check_scores(self.root))

    def test_missing_row_is_found(self):
        self.replace("data/review-replay/verdicts.csv", "astra-r3,105,B1,blocker,published,full\n", "")
        self.assertTrue(check.check_scores(self.root))

    def test_bad_planted_result_is_found(self):
        self.replace("data/review-replay/planted.csv", "caught", "cought")
        self.assertTrue(check.check_scores(self.root))

    def test_minor_result_is_only_for_planted_faults(self):
        self.replace("data/review-replay/planted.csv", "fable-1,control,Neon,pass", "fable-1,control,Neon,minor")
        self.assertTrue(check.check_scores(self.root))

    def test_minor_result_is_not_counted_as_caught(self):
        _, planted = check.load_scores(self.root)
        self.assertEqual(check.planted_cell(planted, "fable-1", False), "3")

    def rows(self, name, change):
        """Rewrite a data file, keeping each row for which change returns a line."""
        path = self.root / "data/review-replay" / name
        lines = [change(line) for line in path.read_text(encoding="utf-8").splitlines()]
        path.write_text("\n".join(line for line in lines if line) + "\n", encoding="utf-8")
        self.assertTrue(check.check_scores(self.root))

    def test_extra_column_is_found(self):
        for name in ("verdicts.csv", "planted.csv"):
            with self.subTest(name):
                path = self.root / "data/review-replay" / name
                good = path.read_text(encoding="utf-8")
                path.write_text(good.rstrip("\n") + ",extra\n", encoding="utf-8")
                self.assertTrue(check.check_scores(self.root))
                path.write_text(good, encoding="utf-8")

    def test_changed_header_is_found(self):
        for name, last in (("verdicts.csv", "verdict"), ("planted.csv", "result")):
            for new in (f"{last},{last}", "other"):
                with self.subTest(name=name, new=new):
                    path = self.root / "data/review-replay" / name
                    good = path.read_text(encoding="utf-8")
                    head, rest = good.split("\n", 1)
                    if "," in new:
                        rest = "".join(f"{line},{line.rsplit(',', 1)[1]}\n" for line in rest.splitlines())
                    path.write_text(head.removesuffix(last) + new + "\n" + rest, encoding="utf-8")
                    self.assertTrue(check.check_scores(self.root))
                    path.write_text(good, encoding="utf-8")

    def test_full_model_name_is_accepted(self):
        self.replace("README.md", "Astra reported 22", "GPT-6.3 Astra reported 22")
        self.assertEqual(check.check_scores(self.root), [])

    def test_missing_scorer_is_found(self):
        self.rows("verdicts.csv", lambda r: "" if r.startswith("opus-2,") and ",Neon," in r else r)

    def test_wrong_set_of_planted_faults_is_found(self):
        self.rows("planted.csv", lambda r: r.replace(",E", ",P"))

    def test_defect_moved_to_another_pull_request_is_found(self):
        self.rows("verdicts.csv", lambda r: r.replace(",105,B6,", ",114,B6,"))

    def test_wrong_name_or_longer_number_is_found(self):
        choosing = "notes/2026-12-22-choosing-a-model.md"
        for file, old, new in (("README.md", "Astra reported 22", "Neon reported 22"),
                               ("README.md", "Astra reported 22", "GPT-6.2 Astra reported 22"),
                               (choosing, "Astra reported 22", "GPT-6.2 Astra reported 22"),
                               ("README.md", "Astra reported 22", "GPT-6.2-Astra reported 22"),
                               (check.NOTE, "credited 0 and 1.", "credited 3 and 4."),
                               (check.NOTE, "online and was credited 0.", "online and was credited 7."),
                               (check.NOTE, "and 0 in rounds 2 and 4", "and 1 in rounds 2 and 4"),
                               (check.NOTE, "instead of 9.", "instead of 90."),
                               (check.NOTE, "reach 27 of 28.", "reach 27 of 280.")):
            with self.subTest(new):
                self.replace(file, old, new)
                self.assertEqual(len(check.check_scores(self.root)), 1)
                self.replace(file, new, old)

    def test_missing_scorer_of_planted_faults_is_found(self):
        path = self.root / "data/review-replay/planted.csv"
        kept = [r for r in path.read_text().splitlines() if not r.startswith("opus-1,") or ",Neon," not in r]
        path.write_text("\n".join(kept) + "\n")
        self.assertTrue(check.check_scores(self.root))

    def test_wrong_severity_is_found(self):
        self.replace("data/review-replay/verdicts.csv", "astra-r3,105,B1,blocker", "astra-r3,105,B1,major")
        self.assertTrue(check.check_scores(self.root))

    def test_scorers_who_credit_different_blockers_are_found(self):
        self.replace("data/review-replay/verdicts.csv", "neon-new,105,B2,blocker,Astra 6.3,partial",
                     "neon-new,105,B2,blocker,Astra 6.3,missed")
        self.assertTrue(check.check_scores(self.root))

    def test_missing_scorer_of_an_effort_run_is_found(self):
        self.rows("verdicts.csv", lambda r: "" if r.startswith("opus-max-2,") and ",Opus 5.6," in r else r)

    def test_missing_planted_faults_of_an_effort_run_are_found(self):
        self.rows("planted.csv", lambda r: "" if r.startswith("opus-xhigh-1,") else r)

    def test_undeclared_and_settled_disputes_are_found(self):
        for run, item, scorer, verdicts in (("opus-max-2", "103,B1", "Opus 5.6", ("partial", "missed")),
                                            ("opus-max-1", "114,B3", "Sonnet 5.5", ("missed", "partial"))):
            with self.subTest(run):
                row = f"{run},{item},blocker,{scorer},"
                self.replace("data/review-replay/verdicts.csv", row + verdicts[0], row + verdicts[1])
                self.assertTrue(check.check_scores(self.root))
                self.replace("data/review-replay/verdicts.csv", row + verdicts[1], row + verdicts[0])

    def test_wrong_costs_are_found(self):
        path = self.root / "data/review-replay/costs.csv"
        good = path.read_text(encoding="utf-8")
        first = good.splitlines()[1]
        for bad in ("", f"{first}\n{first}", first.rsplit(",", 1)[0] + ",free", first.rsplit(",", 1)[0] + ",99.00",
                    first.replace("opus-medium-1", "opus-low-1")):
            with self.subTest(bad):
                path.write_text(good.replace(first, bad, 1), encoding="utf-8")
                self.assertTrue(check.check_scores(self.root))

    def test_wrong_value_is_not_repeated(self):
        private = PrivateDetails.SAMPLES["email address"]
        for name in ("verdicts.csv", "planted.csv", "costs.csv"):
            path = self.root / "data/review-replay" / name
            good = path.read_text(encoding="utf-8")
            head, first, rest = good.split("\n", 2)
            for column in range(first.count(",") + 1):
                with self.subTest(name=name, column=column):
                    cells = first.split(",")
                    cells[column] = private
                    path.write_text("\n".join((head, ",".join(cells), rest)), encoding="utf-8")
                    errors = check.check_scores(self.root)
                    self.assertTrue(errors)
                    self.assertFalse(any(private in e for e in errors), "an error repeats the value")
            path.write_text(good, encoding="utf-8")

    def test_wrong_effort_sentence_is_found(self):
        for old, new in (("were credited 16 to 17.", "were credited 16 to 19."),
                         ("`max` about 4 times.", "`max` about 2 times."),
                         ("at about 4 times the cost", "at about 2 times the cost"),
                         ("is 5 blockers above", "is 7 blockers above"),
                         ("for $44 to $48.", "for $24 to $28."),
                         ("and minor at `max`.", "and caught at `max`."),
                         ("reported 4 of the 6 blockers that Astra missed. The seven", "reported 6 of the 6 blockers that Astra missed. The seven")):
            with self.subTest(new):
                self.replace(check.NOTE, old, new)
                self.assertEqual(len(check.check_scores(self.root)), 1)
                self.replace(check.NOTE, new, old)

    def test_changed_effort_table_is_found(self):
        self.replace(check.NOTE, "| `medium` | Run 1 | 5–6 | 9 |", "| `medium` | Run 1 | 5–6 | 12 |")
        self.assertEqual(len(check.check_scores(self.root)), 1)

    def test_changed_table_and_sentence_are_found(self):
        self.replace(check.NOTE, "| GPT-6.3 Astra | 21 |", "| GPT-6.3 Astra | 25 |")
        self.replace("README.md", "22 of 28", "25 of 28")
        self.assertEqual(len(check.check_scores(self.root)), 2)


class Builders(unittest.TestCase):
    DATA = "data/builder-benchmark/runs.csv"

    setUp, replace = Scores.setUp, Scores.replace

    def test_published_results_match(self):
        self.assertEqual(check.check_builders(self.root), [])

    def test_changed_data_is_found(self):
        row = "Claude Sonnet 5.6,brief,any-llm,7,7,,,4,6.18,no,0.673297\n"
        for new in ("", row * 2, row.replace(",7,7,", ",6,7,"), row.replace(",7,7,", ",7,8,"), row.replace("0.673297", ""),
                    row.replace("0.673297", "0.973297"), row.replace(",4,", ",3,"), row.replace(",4,", ",,"),
                    row.replace("6.18", "16.18"), row.replace(",no,", ",yes,")):
            with self.subTest(new):
                self.replace(self.DATA, row, new)
                self.assertTrue(check.check_builders(self.root))
                path = self.root / self.DATA
                shutil.copy(check.ROOT / self.DATA, path)

    def test_impossible_values_are_found(self):
        issue = "Claude Sonnet 5.6,issue,any-llm,1,7,,,4,9.35,no,0.587885\n"
        fair = "Claude Opus 5.6,issue,deepagents,6,10,5,5,,2.53,no,0.512519\n"
        limit = "Claude Sonnet 5.6,brief,run-checker,62,62,,,,60.00,yes,\n"
        for row, new in ((issue, issue.replace(",1,7,", ",8,7,")), (issue, issue.replace(",1,7,", ",7,7,")),
                         (issue, issue.replace("0.587885", "-0.587885")), (issue, issue.replace(",4,", ",5,")),
                         (fair, fair.replace(",5,5,", ",5,0,")), (fair, fair.replace(",5,5,", ",6,5,")),
                         (fair, fair.replace("2.53", "72.53")), (fair, fair.replace(",6,10,", ",4,10,")), (limit, limit.replace("yes,", "yes,1.000000")), (fair, fair.replace(",6,10,5,5,", ",10,10,4,5,")), (limit, limit.replace("yes", "no"))):
            with self.subTest(new):
                self.replace(self.DATA, row, new)
                self.assertTrue(check.check_builders(self.root))
                shutil.copy(check.ROOT / self.DATA, self.root / self.DATA)

    def test_any_change_of_the_data_is_found(self):
        self.assertEqual(len(check.check_data(self.root)), 0)
        self.replace(self.DATA, "Hy4 Flash,brief,any-llm,7,7,,,1,", "Hy4 Flash,brief,any-llm,7,7,,,4,")
        self.assertEqual(len(check.check_data(self.root)), 1)
        (self.root / "data/review-replay/costs.csv").unlink()
        (self.root / "data/new.csv").write_text("a\n")
        self.assertEqual(len(check.check_data(self.root)), 3)

    def test_wrong_value_is_not_repeated(self):
        self.replace(self.DATA, "0.587885", PrivateDetails.SAMPLES["email address"])
        errors = check.check_builders(self.root)
        self.assertEqual(len(errors), 1)
        self.assertFalse(PrivateDetails.SAMPLES["email address"] in errors[0], "the error repeats the value")

    def test_changed_table_or_sentence_is_found(self):
        for old, new in (("Sonnet worked for at least 139 and", "Sonnet worked for at least 1390 and"), ("at least 241 of 247", "at least 242 of 247"), ("for 66% of", "for 56% of"), ("| Opus 5.6 | 247 |", "| Opus 5.6 | 246 |")):
            with self.subTest(new):
                self.replace(check.BUILDER_NOTE, old, new)
                self.assertEqual(len(check.check_builders(self.root)), 1)
                self.replace(check.BUILDER_NOTE, new, old)


if __name__ == "__main__":
    unittest.main()
