import sqlite3, unittest
from load import create, load_rows, ingest
from monitor import cases, chart


class Monitor(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        create(self.db)

    def test_every_flag_exactly_once(self):
        ingest(self.db)
        q = cases(self.db)
        expanded = [i for r in q for i in range(r[4], r[5] + 1)]
        actual = [
            r[0]
            for r in self.db.execute(
                "select cycle_id from reading where needs_review=1 order by cycle_id"
            )
        ]
        self.assertEqual(expanded, actual)
        self.assertEqual(len(q), 76)
        self.assertEqual(sum(r[6] for r in q if r[8] is None), 78)

    def test_changeover_and_new_day(self):
        run = [
            ("A", 5, 0),
            ("A", 5, 0),
            ("A", 5, 0),
            ("B", 5, 0),
            ("B", 6, 0),
            ("B", 6, 1),
            ("B", 6, 0),
        ]
        load_rows(
            self.db,
            "trial",
            "demo",
            [(i, r, f"2024-06-{d:02}", v, 0, 1) for i, (r, d, v) in enumerate(run, 1)],
        )
        self.assertEqual(
            [(r[4], r[5], r[8]) for r in cases(self.db)],
            [(1, 3, 3), (4, 4, None), (5, 5, None), (7, 7, None)],
        )

    def test_control_no_future_overlap(self):
        z = [(1, 10), (2, 11), (3, None), (4, 30), (5, 31)]
        a = chart(z + [(6, 1000)], 5)
        self.assertEqual(a[:-1], chart(z, 5))
        self.assertAlmostEqual(a[0][5] - a[0][3], 3 / 1.128, places=5)
        self.assertEqual((a[2][-1], a[-1][-1]), ("Unknown", "Signal"))

    def test_published_signals(self):
        ingest(self.db)
        rows = self.db.execute(
            "select cycle_id,usable_weight from reading where recipe='reference_03' order by cycle_id"
        ).fetchall()
        seq = chart(rows)
        self.assertEqual(
            [r[0] for r in seq if r[1] == "Replay" and r[-1] == "Signal"],
            [5295, 5296, 5442, 5698],
        )
        self.assertEqual(sum(r[-1] == "Signal" for r in seq[:250]), 13)


if __name__ == "__main__":
    unittest.main()
