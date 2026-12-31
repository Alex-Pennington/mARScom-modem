# 604je · Seven votes can win outright with hindsight at the first crossing

December 30 · Sindri · P0 I01 / R03 · preliminary access diagnostic.

**The exact boundary is 25 strict decisions released in the frozen
order on 40126412/8.** A verified assignment gives truth seven
votes and every wrong word six or fewer. At 24 releases the
[original wrong leader is guaranteed at least two votes](prefix604jb-results.md)
while truth can win at most two. All earlier prefixes are nested.
Together these results settle unique plurality for **independent
bit and path choices with knowledge of the reference** in this
order. They do not select the right word in a receiver.

## Assignment

[Plan](assign604jd-results.md#next-check-604je) ·
[source](expand604je.py) · [checks](test_expand604je.py).
Keep the four tied digits and first 25 strict digits free.
Reserve the seven truth paths and cap every rival at six votes.
Use only the paths in the current deficient set. For each, draw
80 binary choices using NumPy PCG64 seeded by [604, round, path],
rounds from one and paths from zero. Keep unexposed bits fixed.
Require a unique closed winner. Retain each distinct choice per
path and solve again. Stop at full coverage or twelve rounds.

| Round | Paths tried | Distinct rivals available | Assigned of 1,529 | Deficit |
|---|---:|---:|---:|---:|
| Original | 0 | 594 | 1,215 | 314 |
| 1 | 680 | 627 | 1,327 | 202 |
| 2 | 604 | 652 | 1,392 | 137 |
| 3 | 515 | 666 | 1,447 | 82 |
| 4 | 436 | 680 | 1,479 | 50 |
| 5 | 368 | 690 | 1,506 | 23 |
| 6 | 413 | 697 | 1,527 | 2 |
| 7 | 26 | 698 | 1,529 | 0 |

The 3,042 new choices reuse one signal and involve no new receiver
runs. The final assignment used 576 wrong words, with a maximum of
six votes. A separate exact suffix search verified every one of
the 1,536 winners with no ties. The two searches share the branch
score definitions from [604im](depth604im.cpp). This checks the
search and assignment, with no independent receiver reproduction. Each vector was checked against
its own training path, both endpoints and the frozen coordinates.
Another valid matching may use different words. The capacity and
unique correct plurality must hold.

This is a constructed result on a known failure. It does not
establish a blind selector, a physical channel fit, recovery of
the original message or a gain on independent inputs.

## Reproduction

Use the [604im setup](depth604im-results.md#reproduction) from this
directory with NumPy 2.3.5 and SciPy 1.17.0. The driver reconstructs
one input and the nested choices. No private inputs are required.

~~~sh
python3 -B -m unittest test_assign604jd test_expand604je
OPENBLAS_NUM_THREADS=1 python3 -B expand604je.py
~~~

## Next check 604jf

Sindri · P0 I01 / R03. At this boundary, can each of the seven
truth-accessible paths still select truth if the two bits of a
transmitted digit share a single blend? Freeze the other digits.
Use exact integer checks for every witness or exclusion. Recompute
the necessary vote cap and rival diversity before considering
a paired assignment. No wider panel or receiver changes.
