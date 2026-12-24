import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "cold-email"
sys.path.insert(0, str(ROOT / "scripts"))

import check_email  # noqa: E402
import find_subjects  # noqa: E402
import tracker  # noqa: E402


def examples():
    text = (ROOT / "references" / "examples.md").read_text(encoding="utf-8")
    return re.findall(r"```email mode=(\w+) goal=(\w+)\n(.*?)```", text, re.S)


class SubjectLibrary(unittest.TestCase):
    def setUp(self):
        self.rows = find_subjects.load()

    def test_there_are_1000_unique_lines(self):
        plain = {re.sub(r"[^a-z0-9{}_ ]", "", r["line"].lower()) for r in self.rows}
        self.assertEqual(len(self.rows), 1000)
        self.assertEqual(len(plain), 1000)

    def test_lines_follow_the_rules(self):
        for r in self.rows:
            line = r["line"]
            self.assertLessEqual(len(line.split()), 6, line)
            self.assertNotRegex(line.lower(), r"^(re|fwd?):|!|quick question", line)
            self.assertFalse(check_email.has(check_email.SUBJECT_HYPE, line), line)
            self.assertTrue(r["needs"], line)

    def test_goals_match_the_checker(self):
        self.assertEqual({r["goal"] for r in self.rows}, set(check_email.GOALS))

    def test_fill_leaves_no_blanks(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = find_subjects.main(["--goal", "job", "--fill", "company=Acme", "role=analyst"])
        self.assertEqual(code, 0)
        self.assertNotIn("{", out.getvalue())


class Checker(unittest.TestCase):
    def test_examples_pass(self):
        found = examples()
        self.assertGreaterEqual(len(found), 9)
        for mode, goal, text in found:
            result = check_email.check(text, mode, goal)
            self.assertEqual((result["fix"], result["look"]), ([], []), text[:60])

    def test_bad_email_is_caught(self):
        bad = ("Subject: Re: URGENT OPPORTUNITY\n\nDear Sir,\n\nI hope this email finds you well. "
               "I am passionate about {company}. We are world-class.\n\nBest,\nA")
        joined = " ".join(check_email.check(bad)["fix"])
        for expected in ("fakes a reply", "Unfilled", "No clear ask", "capitals", "urgency"):
            self.assertIn(expected, joined)

    def test_length_modes(self):
        body = "Subject: your docs\n\nHi Al,\n\n" + "The page is slow today. " * 32 + "\n\nWant the fix?\n\nBo"
        self.assertTrue(check_email.check(body, "short")["fix"])
        self.assertFalse(check_email.check(body, "long")["fix"])

    def test_guilt_and_meeting(self):
        text = "Subject: your docs\n\nHi Al,\n\nI still haven't heard back.\n\nCan we do a 30 minute call?\n\nBo"
        result = check_email.check(text, "followup")
        self.assertTrue(any("Guilt" in x for x in result["fix"]))
        self.assertTrue(any("meeting" in x for x in result["look"]))


class Tracker(unittest.TestCase):
    def run_cmd(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tracker.main([*args, "--file", str(self.log)])
        return code, out.getvalue()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "log.csv"

    def test_followups_stop_at_the_limit(self):
        self.run_cmd("add", "--email", "a@acme.com", "--date", "2026-01-02")
        self.assertIn("Nothing due", self.run_cmd("due", "--date", "2026-01-08")[1])
        self.assertIn("follow-up 1", self.run_cmd("due", "--date", "2026-01-09")[1])
        self.run_cmd("followed", "--email", "a@acme.com", "--date", "2026-01-09")
        self.run_cmd("followed", "--email", "a@acme.com", "--date", "2026-01-16")
        self.assertEqual(self.run_cmd("followed", "--email", "a@acme.com")[0], 1)

    def test_stop_is_final(self):
        self.run_cmd("stop", "--email", "a@acme.com")
        self.run_cmd("reply", "--email", "a@acme.com", "--outcome", "positive")
        code, out = self.run_cmd("check", "--email", "A@acme.com")
        self.assertEqual(code, 1)
        self.assertIn("DO NOT SEND", out)

    def test_same_company_is_flagged(self):
        self.run_cmd("add", "--email", "a@acme.com", "--company", "Acme")
        self.assertIn("same company", self.run_cmd("check", "--email", "b@acme.com")[1])


class Checker2(unittest.TestCase):
    def test_machine_phrasing_and_dm(self):
        result = check_email.check("Hi Al, I was impressed, not just by the app but the docs. Send notes?", "dm")
        self.assertEqual(result["fix"], [])
        self.assertTrue(any("machine-written" in x for x in result["look"]))


class Links(unittest.TestCase):
    def test_every_file_named_in_the_skill_exists(self):
        for path in ROOT.rglob("*.md"):
            for name in re.findall(r"`((?:references|scripts)/[\w.-]+)`", path.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / name).exists(), f"{path.name}: {name}")


if __name__ == "__main__":
    unittest.main()
