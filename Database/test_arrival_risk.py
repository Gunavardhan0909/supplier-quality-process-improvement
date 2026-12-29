import unittest, itertools, collections
from arrival_risk import distribution, risk


class TestAllocation(unittest.TestCase):
    def test_enumeration(self):
        brute = collections.Counter()
        for positions in itertools.combinations(range(6), 3):
            carry = peak = 0
            for j in range(0, 6, 2):
                carry = max(
                    0, carry + 6 + 20 * sum(k in positions for k in [j, j + 1]) - 30
                )
                peak = max(peak, carry)
            brute[3, carry, peak] += 1
        self.assertEqual(distribution([2] * 3, 3, 30), brute)

    def test_empty_and_max(self):
        self.assertEqual(risk([10] * 6, 0, 30)[2:], [1.0, 1.0, 0])
        self.assertEqual(risk([10] * 6, 17, 230)[2:], [1.0, 1.0, 0])
        with self.assertRaises(ValueError):
            risk([10], 11, 50)

    def test_more_capacity(self):
        results = [risk([10] * 6, 17, c) for c in range(80, 231, 10)]
        self.assertTrue(
            all(
                a[2] <= b[2] and a[3] <= b[3] and a[4] >= b[4]
                for a, b in zip(results, results[1:])
            )
        )
        self.assertTrue(all(r[2] <= r[3] for r in results))


if __name__ == "__main__":
    unittest.main()
