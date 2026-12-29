import sqlite3, unittest
from load import create, ingest, load_rows


class Load(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        create(self.db)

    def test_no_double_count(self):
        self.assertTrue(ingest(self.db))
        self.assertFalse(ingest(self.db))
        self.assertEqual(
            self.db.execute(
                "select count(*),count(usable_weight),sum(needs_review),sum(needs_review*trace_missing) from reading"
            ).fetchone(),
            (7861, 5008, 2853, 2781),
        )

    def test_rollback(self):
        row = (1, "run", "2024-06-05", 85.0, 0, 60)
        for repeat in [row, (3, *row[1:]), (2, "other", "2024-06-05", -1, 0, 60)]:
            with self.assertRaises((ValueError, sqlite3.IntegrityError)):
                load_rows(self.db, "trial", "fake", [row, repeat])
            for t in ("source", "condition_name", "cycle"):
                self.assertEqual(
                    self.db.execute("SELECT count(*) FROM " + t).fetchone()[0], 0
                )

    def test_all_zero_is_unknown(self):
        ingest(self.db)
        empty = self.db.execute(
            "select recipe,cycles,positive_mean from coverage where positive_rows=0 order by recipe"
        ).fetchall()
        self.assertEqual(
            empty, [("reference_02", 1154, None), ("reference_04", 1607, None)]
        )


if __name__ == "__main__":
    unittest.main()
