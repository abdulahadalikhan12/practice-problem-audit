"""Pick three wrong answers so that the size of the right one gives nothing away.

pick(answer, candidates, rng): candidates are wrong answers, most plausible first.
It draws how many should sit below the answer (0 to 3), then takes the most plausible
candidates on each side. If one side is too short it uses the nearest count it can.
"""
import collections
import random


def pick(answer, candidates, rng=random):
    pool = list(dict.fromkeys(c for c in candidates if c != answer))
    below = [c for c in pool if c < answer]
    above = [c for c in pool if c > answer]
    if len(pool) < 3:
        raise ValueError("need at least three different wrong answers")
    possible = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    target = rng.randrange(4)
    k = min(possible, key=lambda x: (abs(x - target), rng.random()))
    return below[:k] + above[:3 - k]


# Demo: wrong answers a student could really reach, most plausible first.
def times(rng):
    a, b = rng.randint(3, 9), rng.randint(3, 9)
    return a * b, [a * (b + 1), a * (b - 1), a + b, b * (a + 1), b * (a - 1), a * b + 10, a * b - 1]


def minus(rng):
    a, b = rng.randint(200, 900), rng.randint(101, 199)
    # borrowing slips, adding instead, and taking the smaller digit from the larger
    flipped = int("".join(str(abs(int(x) - int(y))) for x, y in zip(str(a), str(b))))
    return a - b, [a - b + 10, a - b - 10, a + b, flipped, a - b + 100, a - b - 100, a - b + 1, a - b - 1]


def main():
    rng = random.Random(0)
    for name, make in (("multiplication", times), ("subtraction", minus)):
        for label, choose in (("first three", lambda a, c: [x for x in dict.fromkeys(c) if x != a][:3]),
                              ("pick()", lambda a, c: pick(a, c, rng))):
            ranks = collections.Counter()
            for _ in range(4000):
                answer, candidates = make(rng)
                ranks[sum(w < answer for w in choose(answer, candidates))] += 1
            shares = "  ".join(f"{ranks[i] / 4000:4.0%}" for i in range(4))
            print(f"{name:15}{label:12} smallest to largest: {shares}")


if __name__ == "__main__":
    main()
