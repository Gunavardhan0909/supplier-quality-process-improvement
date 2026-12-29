import unittest
from shadow import shadow, verify


class TestShadow(unittest.TestCase):
    def test_batch_parity(self):
        verify()

    def test_gaps_stop_processing(self):
        with self.assertRaises(ValueError):
            list(shadow([(1, "day", "A", 1), (3, "day", "A", 1)]))

    def test_stream_does_not_wait(self):
        batch = [(i, "day", "A", int(i != 5)) for i in range(1, 7)]
        values = list(shadow(batch))
        self.assertEqual(
            [v[2] for v in values], ["Open", "Link", "Escalate", "Link", "Open"]
        )
        for i in range(1, 7):
            self.assertEqual(list(shadow(batch[:i])), [v for v in values if v[0] <= i])


if __name__ == "__main__":
    unittest.main()
