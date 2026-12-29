"""Synthetic boundary tests only. No pilot outcomes are supplied."""

from pilot_check import evaluate, HEADER
import sqlite3, unittest


def sample(i, screen="Hold", truth="Gap"):
    return dict(
        zip(HEADER, [str(i), f"g{i}", "A", "op1", "qa2", screen, truth, "test", "5"])
    )


class TestPilot(unittest.TestCase):
    def test_denominator(self):
        samples = [sample(i) for i in range(58)] + [
            sample(100 + i, "Review", "Complete") for i in range(100)
        ]
        self.assertGreater(evaluate(samples, 0.05)["upper95_zero_miss"], 0.05)
        self.assertTrue(evaluate(samples, 0.05)["decision"].startswith("INCOMPLETE"))
        samples.append(sample(58))
        self.assertLess(evaluate(samples, 0.05)["upper95_zero_miss"], 0.05)
        self.assertTrue(evaluate(samples, 0.05)["decision"].startswith("PRESENT"))

    def test_never_close_on_empty(self):
        for rows in [
            [],
            [sample(0, "Review", "Complete")],
            [sample(i) for i in range(60)],
        ]:
            self.assertTrue(evaluate(rows, 0.1)["decision"].startswith("INCOMPLETE"))

    def test_stop_before_threshold(self):
        self.assertTrue(
            evaluate([sample(0, "Review")], 0.2)["decision"].startswith("STOP")
        )
        self.assertTrue(
            evaluate([sample(0, "Hold", "Complete")], 0.2)["decision"].startswith(
                "REVIEW"
            )
        )

    def test_conflicts(self):
        for change in [
            dict(independent_group="G1"),
            dict(case_id="1"),
            dict(screen="invalid"),
            dict(reviewer_code="OP1"),
            dict(rule_version="B"),
            dict(evidence_code=" "),
            dict(review_minutes="nan"),
        ]:
            with self.assertRaises((ValueError, sqlite3.IntegrityError)):
                evaluate([sample(1), {**sample(2), **change}], 0.05)


if __name__ == "__main__":
    unittest.main()
