# practice-problem-audit

Infinilearn, a math game for grades 2 to 9, publishes sample problems for each Common Core standard, taken [straight from the game](https://www.infinilearn.com/standards). This checks 1,374 of them and asks one question: how much can a student get right without reading the problem?

## Result

Most of it is clean. The right answer is always among the options, no option is repeated, the 48 plain arithmetic problems I could recompute were all correct, and the answer is spread evenly over the four positions.

The size of the numbers does give something away. In 608 problems the four options are four different plain numbers:

| The right answer is the | Problems | Share |
|---|---|---|
| smallest | 101 | 16.6% |
| **second smallest** | **274** | **45.1%** |
| second largest | 197 | 32.4% |
| **largest** | **36** | **5.9%** |

So "always pick the second smallest" gets about 45% where blind guessing gets 25%. To check I had not just fitted a rule to the data, I chose the rule on half of the pages and scored it on the other half: 143 of 304, or 47.0%. The pattern shows up in every grade from 2 to 8, but not in the 25 Algebra 1 problems (7 of 25).

It matters for an adaptive game because a child who notices it looks stronger than they are.

## Run it

Python 3.12+, nothing to install.

```
python fetch.py        # 233 public pages, one request every 0.7 s, cached
python audit.py        # full output of my run is in results.txt
python balance.py      # demo of the fix
python -m unittest     # 7 tests
```

The problems themselves are Infinilearn's and are not included here.

## A fix

`balance.py` picks wrong answers in two steps: draw how many should be smaller than the right answer, then take the most believable candidates on each side. On two small question types I wrote myself, the right answer lands in each of the four places 22% to 30% of the time. When a problem has no sensible smaller wrong answer (the answer is 1, say), it does the best it can, so some skew will remain.

## Limits

- These are the published samples from 23 December 2026, six or fewer per standard. I have not played the game or seen its question code. If the game writes wrong answers differently there, this may not hold.
- Only the plain-number problems are covered. Fractions, expressions and text options are not.
- I recomputed 48 answers, not all 1,374.
- I have no student data, so I cannot say whether any child uses this.

Independent work, not affiliated with Infinilearn. Written with AI assistance.
