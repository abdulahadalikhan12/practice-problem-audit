"""What can a student get right without reading the question?

Looks only at the options of each four-choice problem saved by fetch.py.
"""
import collections
import json
import math
import pathlib
import re

HERE = pathlib.Path(__file__).parent
RANKS = ["smallest", "second smallest", "second largest", "largest"]


def number(option):
    """Value of a plain number, optionally with $, a comma, % or a unit. Otherwise None."""
    m = re.fullmatch(r"([−-]?)\$?(\d[\d,]*\.?\d*|\.\d+)\s*(%|[a-zA-Z°²³ ]*)", option.strip())
    if not m:
        return None
    return (-1 if m[1] else 1) * float(m[2].replace(",", ""))


def same_unit(options):
    return len({re.sub(r"[−\-$\d,.\s]", "", o) for o in options}) == 1


def rank(options, answer):
    """0 if the answer is the smallest option ... 3 if the largest. None if not comparable."""
    values = [number(o) for o in options]
    if len(options) != 4 or None in values or len(set(values)) != 4 or not same_unit(options):
        return None
    return sorted(values).index(number(answer))


def p_value(hits, n, chance=0.25):
    """Probability of at least this many hits if the answer's rank were random."""
    return math.fsum(math.comb(n, k) * chance**k * (1 - chance) ** (n - k)
                     for k in range(hits, n + 1))


def arithmetic(question):
    """Value of a question that is only 'a op b = ?' (up to three numbers), else None."""
    m = re.fullmatch(r"(?:What is |Calculate: )?((?:\d[\d,]*(?:\.\d+)? [+−×÷-] ){1,2}"
                     r"\d[\d,]*(?:\.\d+)?)(?: = \?|\?)?", question)
    if not m:
        return None
    expression = m[1].replace(",", "")
    for sign, op in ("−-", "×*", "÷/"):
        expression = expression.replace(sign, op)
    return eval(expression)  # only digits, dots, spaces and + - * / can reach here


def main():
    problems = json.loads((HERE / "_problems.json").read_text(encoding="utf-8"))
    four = [p for p in problems if len(p["options"]) == 4]
    print(f"{len(problems)} problems, {len(four)} with four options\n")

    missing = [p for p in problems if p["options"] and p["answer"] not in p["options"]]
    repeated = [p for p in problems if len(set(p["options"])) < len(p["options"])]
    sums = [(p, arithmetic(p["question"])) for p in problems]
    sums = [(p, v) for p, v in sums if v is not None and number(p["answer"]) is not None]
    wrong = [p for p, v in sums if not math.isclose(v, number(p["answer"]))]
    place = collections.Counter(p["options"].index(p["answer"]) for p in four)
    print(f"answer missing from options: {len(missing)}; repeated options: {len(repeated)}")
    print(f"plain arithmetic recomputed: {len(sums)}, wrong: {len(wrong)}")
    print("position of the answer (1st to 4th):", [place[i] for i in range(4)], "\n")

    ranked = [(p, rank(p["options"], p["answer"])) for p in four]
    ranked = [(p, r) for p, r in ranked if r is not None]
    counts = collections.Counter(r for _, r in ranked)
    n = len(ranked)
    print(f"{n} problems with four different numbers. The answer is the")
    for i, name in enumerate(RANKS):
        print(f"  {name:16}{counts[i]:4}  {counts[i] / n:6.1%}")

    # Choose the rule on half of the pages, score it on the other half.
    pages = sorted({p["url"] for p, _ in ranked})
    learn = set(pages[::2])
    seen = collections.Counter(r for p, r in ranked if p["url"] in learn)
    best = seen.most_common(1)[0][0]
    test = [r for p, r in ranked if p["url"] not in learn]
    hits = sum(r == best for r in test)
    print(f"\nrule learned on half the pages: always pick the {RANKS[best]}")
    print(f"on the other half: {hits} of {len(test)} right ({hits / len(test):.1%}); "
          f"blind guessing is 25%, p = {p_value(hits, len(test)):.0e}")

    print("\nby grade, share where the answer is second smallest / largest")
    for grade in "2345678":
        g = [r for p, r in ranked if f"/{grade}-" in p["url"]]
        print(f"  grade {grade}: {g.count(1) / len(g):4.0%} / {g.count(3) / len(g):3.0%}  (n={len(g)})")


if __name__ == "__main__":
    main()
