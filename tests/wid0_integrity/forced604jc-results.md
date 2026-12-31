# 604jc · Four votes are fixed, but the wrong votes need at least 255 distinct words

December 30 · Sindri · P0 I01 / R03 · preliminary bound.

**No individual rival proves exclusion at this boundary.** At
40126412/8, after freeing all four ties and the 25 weakest strict
decisions, only four votes are unavoidable for specific wrong
words. The original leader keeps two and two other words keep
one each. The largest floor is below the seven-vote truth ceiling.
This leaves the joint allocation unresolved.

[Plan](prefix604jb-results.md#next-check-604jc) ·
[calculation](forced604jc.py) · [checks](test_forced604jc.py).
Freeze the [604jb crossing](prefix604jb-results.md) and partition
all 1,536 paths by their original [604iz winner](coherence604iz-results.md).
The original 222 distinct winners are all wrong. For each path,
minimize the signed contribution of its own winner independently
at every free bit. Against each rival a bit either cancels or
contributes twice its signed value. If the original word still
wins at this minimum it must win under every allowed blend.
Every other result gives a witness against a forced vote.

| Original group | Paths | Words | Paths forced to keep their own winner |
|---|---:|---:|---:|
| 28-bit error leading in 604iz | 175 | 1 | 2 |
| Remaining winners | 1,361 | 221 | 2 |

The first group reused the exact adverse choices from 604jb.
The remaining paths were checked once, with no tied winners.
An independent suffix search confirmed both new forced votes.
A word absent from the original winners cannot have a positive
floor since the original assignment is feasible. Consequently
the 112-vote rival seen with hindsight has no more than two
unavoidable votes. The minima need not be jointly attainable.

## Necessary diversity

With at most seven truth votes a unique plurality allows at most
six per wrong word. At least 1,529 wrong votes therefore need at
least 255 distinct words. Even filling all 222 original words to
capacity leaves 197 votes requiring at least 33 additional words.
This is a necessary condition only. It is not a constructive
assignment, a delivery improvement or an estimate of error rates.

## Reproduction

The analysis reused stored observations and prior winner lists.
From this directory with the [604im setup](depth604im-results.md#reproduction)
the following regenerates this single fixture and the adverse choices.

~~~sh
python3 -B -m unittest test_forced604jc
OPENBLAS_NUM_THREADS=1 python3 -B forced604jc.py
~~~

## Next check 604jd

Sindri · P0 I01 / R03. On the same 25-digit crossing, reserve all
seven truth-accessible paths. For every remaining path collect
verified unique winners from the agreement baseline, the favorable
and adverse assignments and earlier nested prefixes that respect
the same fixed digits. Solve a bipartite assignment with one word
per path and capacity six per rival. Verify all 1,529 assignments
against their generating choices if feasible. Otherwise isolate
a deficient set of paths and report the deficit for the available
witnesses only. Do not infer impossibility for unseen mixtures.
No signal panel or receiver changes.
