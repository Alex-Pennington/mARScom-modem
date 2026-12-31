# 604jb · Releasing weak decisions frees one word but exposes another rival

December 30 · Sindri · P0 I01 / R03 · preliminary oracle diagnosis.

**Keep the receiver unchanged.** Even using the reference to choose
independent blends, the original wrong leader blocks a unique correct
plurality through the first 24 and 26 strict comparisons released,
respectively. On 40126433/5 the next release permits a correct
plurality by three votes. On 40126412/8 another wrong word still
wins in the tested assignment. Neither result is a delivery gain.

## Boundary check

[Plan](ties604ja-results.md#next-check-604jb) ·
[source](prefix604jb.py) · [checks](test_prefix604jb.py).
Start with [604ja](ties604ja-results.md) ties free. Release strict
digits by increasing absolute difference in the two exact agreement
ratios, breaking equality by lower transmitted index. Each released
bit on each path can blend the two views independently. The maximum
truth count cannot fall and forced support for the original wrong
leader cannot rise. Use binary search and check the adjacent counts
with the [604iu extrema](reach604iu-results.md). Both original
leaders match cut 24, so its all-free bounds apply to the same words.

Counts give maximum truth / minimum original wrong. Indices start
at zero. The prefix length counts only strict decisions.

| Seed / word | Free ties | Strict digits | First crossing | Last digit released | Before | At crossing |
|---|---:|---:|---:|---:|---:|---:|
| 40126412 / 8 | 4 | 36 | 25 | 22 | 2 / 2 | 7 / 2 |
| 40126433 / 5 | 2 | 38 | 27 | 6 | 154 / 162 | 155 / 152 |

The crossing applies to this order only. Other subsets may behave
differently. A tie at the boundary still excludes a unique win.

## Exploratory assignment

Use the favorable extreme wherever truth wins. Otherwise use the
adverse extreme for paths originally won by the wrong leader and
the original agreement choice elsewhere. Verify that the assignment
simultaneously achieves both counts, then tally **all** other words.
On 40126412/8 the largest remaining rival receives 112 votes against
seven. On 40126433/5 no rival exceeds 152 against 155. These are
label-dependent choices on stored observations. The first result
leaves open whether the 112 votes can be dispersed. No independent
rate, full payload repair or operational selector follows.

## Reproduction

With the [604im setup](depth604im-results.md#reproduction), from
this directory run the following. This study reused the existing
paired traces and winners. Reconstruction needs only the two seeds.

~~~sh
python3 -B -m unittest test_prefix604jb
OPENBLAS_NUM_THREADS=1 python3 -B prefix604jb.py
~~~

## Next check 604jc

Sindri · P0 I01 / R03. Freeze 40126412/8 at the 25-digit crossing.
For each distinct wrong winner of the original agreement mask
compute its forced support on its original paths by minimizing
its own signed soft inputs on free coordinates. The path groups
are disjoint. Reject every unique truth plurality if any word
retains seven votes. Otherwise leave the joint allocation open.
No wider panel or receiver substitution.
