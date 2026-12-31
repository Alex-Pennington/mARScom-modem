# 604ix · A 28-bit error can win at least 1,125 paths with paired digits

December 30 · Sindri · P0 I01 / R03 · preliminary bound on one word.

**Reject ranking by maximum possible support even if both bits of
a digit must share a view.** On 40126412/8 the same wrong word can
win at least 1,125 of 1,536 paths across all 64 training states.
Truth can win at most 254 in the larger independent-bit family.
The difference is at least 871 votes. No claim that 1,125 is optimal.

## Construction

[Plan](omit604iw-results.md#next-check-604ix) ·
[source](couple604ix.py) · [checks](test_couple604ix.py).
Start with the [cut-24](plurality604iq-results.md) plurality,
which differs from truth in 28 of 40 bits. Keep its 204 unique
wins unchanged. On the remaining 1,332 paths, for each transmitted
digit select the larger sum of the two soft values signed by that
word. Choose raw on equality. Score the entire closed trellis.
This maximizes the proposed word's own additive score per path.
It need not maximize its margin over other words.

The same word won 921 additional paths. The other 411 went to
different proposals. No ties occurred. Rechecked **all 921** extra
wins with a separate integer trellis, including the signed score
of the emitted word. Each path contributes at most one vote.
The [truth ceiling](reach604iu-results.md) applies because every
paired choice is also an allowed independent-bit choice. This
settles the scope left open by the earlier 278-vote example.

The construction deliberately favors one proposal, with a different
mask allowed on every path. The paths share observations. This is
a counterexample to a ranking method on one previously wrong delivery,
without any change to the stock 17-bit error or the receiver. It
cannot estimate an error rate, establish a channel model or rule
out every decision based on the two views.

## Reproduction

Used cached [604im](depth604im-results.md#reproduction) observations
and 604iq winners. With that build setup, from this directory run
the following. The driver rebuilds just the 40126412 fixture.
Use [604iu](reach604iu-results.md#reproduction) to reconstruct
the previously checked truth ceiling separately if needed.

~~~sh
python3 -B -m unittest test_couple604ix
OPENBLAS_NUM_THREADS=1 python3 -B couple604ix.py
~~~

## Next check 604iy

Sindri · P0 I01 / R03. Remove path-specific freedom. Choose one
common mask of 40 digit decisions by maximizing the cut-24 leader's
signed sum across all 1,536 paths. Use raw on equality. Apply it
unchanged to every path including the original 204. Require at
least 255 unique wins by that same wrong word to exclude maximum
support with a common mask. Check the comparison against both
constant views. No inference of optimality if the witness fails.
