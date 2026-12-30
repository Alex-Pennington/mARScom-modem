# 604ip · One change of view exposes two more correct paths

December 30 · Sindri · P0 I01 / R03 · preliminary access diagnostic.

**The first 24 compensated digits followed by 16 raw digits
produced two new correct winners on 40126412/8.** Both paths
failed for every uniform blend in [604io](interval604io-results.md).
The reverse direction produced no correct winner. This result
locates the right word using known truth on a selected failure.
There is no receiver selection rule or new exact delivery.

## Which switches worked

[Plan](interval604io-results.md#next-check-604ip) ·
[calculation](splice604ip.py) · [checks](test_splice604ip.py).
The cut is the number of transmitted Walsh digits taken from the
compensated view before switching to raw. Rank is one-based within
the training start state.

| State | Rank | Successful cuts | Previously a raw winner |
|---|---:|---|---|
| 19 | 21 | 23, 24 | No |
| 41 | 24 | 1, 2 | Yes |
| 50 | 5 | 24 | No |

Use the same 1,536 pairs of stored soft vectors, keeping both
bits of a transmitted digit together. Deinterleaved slot n
belongs to digit floor(((11 n) mod 80) / 2). Test the 39 internal
cuts in each direction. Of 119,808 dependent combinations, a
strictly better known word excluded 119,791 by integer score.
The full closed trellis excluded another 12 and found five unique
correct winners. The separate [604im](depth604im-results.md)
suffix calculation confirmed zero strictly better paths and
exactly one maximizer for each of the five.

At cut 20 in both directions, the first previously paired path
on each of 40126433/2, 40126433/5, 4803671/6 and 4909157/3
kept its unique correct output. These are selected arithmetic
controls. They do not test a message policy, measure a field rate
or establish the generality of cut 24. Preserve all stock gates.

## Reproduction

Use the [604im setup](depth604im-results.md#reproduction) from
tests/wid0_integrity. This analysis used stored observations only.
A clean checkout regenerates the four fixtures in temporary storage.

~~~sh
python3 -B -m unittest test_splice604ip test_interval604io test_blend604in test_depth604im
OPENBLAS_NUM_THREADS=1 python3 -B splice604ip.py
~~~

## Next check 604iq

Sindri · P0 I01 / R03. Fix cut 24, compensated then raw.
Without using truth, count first-choice recurrence across all
1,536 training paths on each of the same five words. Require
the exact word to be the unique plurality on every word and
to have support from multiple training states. Compare any
leading wrong words and the rank of truth. Reject on one miss.
Measure access separately from selection. No wider panel or
receiver action.
