"""Input reconciliation, edge cases and checks on the saved chronological study."""

import csv
import sqlite3
import unittest

import numpy as np
import yield_review as study


class YieldTests(unittest.TestCase):
    def test_alignment(self):
        x, t, y = study.source()
        self.assertEqual(x.shape, (1567, 590))
        self.assertEqual(len(t) - len(set(t)), 33)
        self.assertEqual(np.isnan(x).sum(), 41951)
        self.assertEqual(sum(y), 104)
        self.assertEqual(sum(v for d, v in zip(t, y) if d.month < 9), 65)

    def test_eligibility_and_direction(self):
        flag = np.repeat([True, False], 10)
        self.assertIsNone(study.contrast(np.ones(20), flag))
        self.assertIsNone(study.contrast(np.r_[np.nan, np.arange(19)], flag))
        self.assertEqual(study.contrast(np.arange(20), flag)[2], 0)
        self.assertEqual(study.contrast(np.arange(20), ~flag)[2], 1)

    def test_limits(self):
        self.assertAlmostEqual(study.wilson(0, 10)[1], 0.277533, places=5)
        self.assertAlmostEqual(study.wilson(10, 10)[1], 1.0)

    def test_weighted_days(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE test(stamp,failed,missing)")
        db.executemany(
            "INSERT INTO test VALUES(?,?,0)",
            [("2008-09-01", 1)] + [("2008-09-04", 0)] * 9,
        )
        days = db.execute((study.BASE / "yield.sql").read_text()).fetchall()
        self.assertAlmostEqual(days[-1][-1], 0.1)

    def test_published_results(self):
        def rows(name):
            with (study.BASE / "outputs" / name).open() as f:
                return list(csv.DictReader(f))

        daily = rows("daily.csv")
        self.assertEqual(sum(int(x["tests"]) for x in daily), 1567)
        self.assertEqual(sum(int(x["failures"]) for x in daily), 104)
        self.assertEqual(sum(x["status"] == "Monitor" for x in daily), 46)
        training = rows("discovery.csv")
        self.assertEqual(len(training), 420)
        self.assertEqual(
            [x["column_zero_based"] for x in training if float(x["BH_q"]) <= 0.05],
            ["59", "21"],
        )
        challenge = rows("replication.csv")
        self.assertEqual(
            [x["column_zero_based"] for x in challenge],
            [x["column_zero_based"] for x in training[:5]],
        )
        self.assertTrue(all(x["result"] == "Unconfirmed" for x in challenge))


if __name__ == "__main__":
    unittest.main()
