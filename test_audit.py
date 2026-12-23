import random
import unittest

from audit import arithmetic, number, p_value, rank
from balance import pick


class Audit(unittest.TestCase):
    def test_number(self):
        self.assertEqual([number(s) for s in ["$1,200", "−3", "45°", "5.5 cm", "10%"]],
                         [1200, -3, 45, 5.5, 10])
        self.assertEqual([number(s) for s in ["1/2", "x + 3", "9 + 9", "(1, 2)"]], [None] * 4)

    def test_rank(self):
        self.assertEqual(rank(["31", "14", "42", "27"], "27"), 1)
        self.assertEqual(rank(["-5", "2", "0", "9"], "-5"), 0)
        self.assertIsNone(rank(["2 minutes", "65 seconds", "3 minutes", "1 minutes"], "2 minutes"))
        self.assertIsNone(rank(["1", "2", "3"], "2"))

    def test_arithmetic(self):
        self.assertEqual(arithmetic("523 − 187 = ?"), 336)
        self.assertEqual(arithmetic("What is 7 × 40?"), 280)
        self.assertIsNone(arithmetic("Solve: 3/7 = 9/x"))

    def test_p_value(self):
        self.assertAlmostEqual(p_value(0, 10), 1)
        self.assertAlmostEqual(p_value(2, 2), 0.0625)


class Balance(unittest.TestCase):
    def test_every_rank_is_equally_likely(self):
        rng = random.Random(1)
        counts = [0] * 4
        for _ in range(4000):
            counts[sum(w < 50 for w in pick(50, [40, 60, 45, 55, 49, 51], rng))] += 1
        self.assertTrue(all(900 < c < 1100 for c in counts), counts)

    def test_one_sided_pool_still_gives_three(self):
        chosen = pick(1, [2, 3, 4, 5], random.Random(1))
        self.assertEqual(chosen, [2, 3, 4])

    def test_answer_and_repeats_never_offered(self):
        self.assertEqual(sorted(pick(5, [5, 4, 4, 6, 7], random.Random(1))), [4, 6, 7])


if __name__ == "__main__":
    unittest.main()
