# 604iu · Truth can win a plurality with hindsight but loses on maximum support

December 30 · Sindri · P0 I01 / R03 · preliminary access diagnostic.

**Reject ranking by the most votes a word could obtain.** At
40126412/8 truth can win at most 254 of 1,536 paths. One wrong
word wins 278 under a single permitted assignment. At 40126433/5
truth can win at most 338 and a wrong word already won 374 in
[604iq](plurality604iq-results.md). No ranking by that maximum
can uniquely favor truth on either word. There is no new delivery.

## Scope clarification · December 30

The 278 witness for 40126412/8 uses **independent bit choices**.
It does not by itself settle the smaller family in which the two
bits of a transmitted digit must share a blend. The cut-24 wrong
leader has only 204 votes there. For 40126433/5 the 374 witness
already uses one choice per digit, so the rejection extends to
that smaller family containing cut 24. Both arguments assume no
weights outside the original per-bit family. The reproduction
now also checks the encoded score of each selected extremal
winner against its exact closed trellis score on 30 anchors.

## Frozen bounds

[Plan](cube604it-results.md#next-check-604iu) ·
[calculation](reach604iu.py) · [tests](test_reach604iu.py).
Allow a distinct blend for every soft bit on each training path.
Favor truth by maximizing its signed contribution at each bit.
Disfavor the leading wrong cut-24 word by minimizing its signed
contribution. These are simultaneous extremes against every other
word. Equal signs cancel and opposite signs double the contribution.
A word forced to win must already have won at cut 24. Only those
paths need a minimum check. No tied extrema occurred.

| Seed / word | Maximum truth votes | States | Wrong leader votes at cut 24 | Forced votes for that leader | Leader bit errors |
|---|---:|---:|---:|---:|---:|
| 40126412 / 8 | 254 | 61 | 204 | 0 | 28 |
| 40126433 / 2 | 1,375 | 64 | 136 | 34 | 22 |
| 40126433 / 5 | 338 | 61 | 374 | 70 | 20 |
| 4803671 / 6 | 1,221 | 64 | 208 | 109 | 23 |
| 4909157 / 3 | 1,251 | 64 | 489 | 49 | 23 |

The wrong floor never reached the truth ceiling. That comparison
alone proves neither a strict plurality nor its impossibility.

## Can the available choices ever give truth a plurality?

As a follow-up, use the truth-favoring inputs on every path.
Then retain them only where truth actually wins, returning all
other paths to cut 24. Both assignments use **known truth**.
Neither is an operational rule. The second assignment constructs
a strict plurality for truth on all five words. The same path
count can give a different ranking because the wrong votes move.

| Seed / word | Truth votes in both | Most votes for any wrong word with favorable inputs | Most wrong votes with cut-24 fallback |
|---|---:|---:|---:|
| 40126412 / 8 | 254 | 278 | 188 |
| 40126433 / 2 | 1,375 | 53 | 46 |
| 40126433 / 5 | 338 | 316 | 295 |
| 4803671 / 6 | 1,221 | 147 | 145 |
| 4909157 / 3 | 1,251 | 162 | 131 |

These results concern four selected signals. No independent
accuracy estimate, physical channel fit or change to recovery.

## Reproduction

Use the [604it environment](cube604it-results.md)
with the [604im compiler setup](depth604im-results.md#reproduction).
Check all 20 selected truth outcomes against 604it. Recheck those
maxima and the ten selected wrong minima by a separate integer
trellis. The calculation used stored scores. The standalone command
regenerates the four fixtures in temporary storage.

~~~sh
python3 -B -m unittest test_reach604iu test_cube604it
OPENBLAS_NUM_THREADS=1 python3 -B reach604iu.py
~~~

## Next check 604iv

Sindri · P0 I01 / R03. Score every distinct cut-24 proposal
without the reference. For each transmitted digit let one signed
bit choose its better view and score only the other bit in that
view. Reverse roles and sum both contributions across all digits
and training paths. Average the views on ties. Compare plain
averaging, raw and compensated scores. Require unique correct
leaders on all five words. Reject any wrong leader. Shared fits
prevent treating the two bits as independent observations. No
selection in the receiver or new signals.
