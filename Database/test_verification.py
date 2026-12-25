"""Regression tests use independent in-memory builds. No operational records are written."""

import contextlib
import io
import json
import sqlite3
import unittest
import build


class Review(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        with contextlib.redirect_stdout(io.StringIO()):
            build.migrate(
                self.db, json.loads((build.DATA / "Register.json").read_text())
            )

    def state(self):
        return self.db.execute(
            "SELECT FindingState FROM qFindingStatus WHERE FindingID='NC01'"
        ).fetchone()[0]

    def record(
        self,
        result="Fail",
        evidence="Index missed a repeat in the challenge file",
        reviewer="P01",
        day="2026-11-05",
        due="2026-11-10",
    ):
        self.db.execute(
            """INSERT INTO tblReviewEvents
            (ActionID, ReviewerID, ReviewedOn, Outcome, Evidence, FollowUpOn)
            VALUES('CA01',?,?,?,?,?)""",
            (reviewer, day, result, evidence, due),
        )

    def test_reopen_and_retest(self):
        self.assertEqual(self.state(), "Closed")
        self.record()
        self.assertEqual(self.state(), "Open")
        self.assertEqual(
            self.db.execute("SELECT ActionID, FollowUpOn FROM qReopened").fetchall(),
            [("CA01", "2026-11-10")],
        )
        self.record(
            "Pass",
            "Retest of the corrected index matched all challenge codes",
            day="2026-11-09",
            due=None,
        )
        self.assertEqual(self.state(), "Closed")
        self.assertEqual(
            self.db.execute(
                "SELECT Outcome FROM tblReviewEvents WHERE ActionID='CA01' ORDER BY EventID"
            ).fetchall(),
            [("Pass",), ("Fail",), ("Pass",)],
        )

    def test_original_failure_cannot_silently_edit_closed_record(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE tblActions SET Effectiveness='Failed verification, recurrence observed' WHERE ActionID='CA01'"
            )

    def test_block_shortcuts(self):
        self.record()
        for command in (
            "UPDATE tblActions SET Stage='Verified' WHERE ActionID='CA01'",
            "UPDATE tblReviewEvents SET Outcome='Pass'",
            "DELETE FROM tblReviewEvents",
        ):
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(command)
        self.assertEqual(self.state(), "Open")

    def test_invalid_events(self):
        for kw in [
            dict(reviewer="P06"),
            dict(day="2026-10-24"),
            dict(day="2026-10-27"),
            dict(evidence="  "),
            dict(due=None),
            dict(due="2026-11-01"),
            dict(result="Maybe"),
        ]:
            with self.subTest(**kw), self.assertRaises(sqlite3.IntegrityError):
                self.record(**kw)
        self.assertEqual(self.state(), "Closed")


if __name__ == "__main__":
    unittest.main()
