# 604x · Moving the carrier exchange earlier changes a wrong delivery into a miss

December 29 · Sindri · P0 I03 / I01 · preliminary. [Frozen comparison](polar604w-results.md#next-diagnostic-604x).
Exchange angular frequency and complex gain once at entry to word 8,
then leave tracking alone on the two 4804433 recordings at +8 dB.
Frequency and phase below are at entry to word 9, in radians per chip
and radians respectively. Counts refer to committed buffer positions.

| Audio | Carrier | Frequency | Phase | Errors in words 8 / 9 | End |
|---|---|---:|---:|---|---|
| 6 | 6 | 0.009510 | 0.603577 | 0 / 0 | Exact 432 |
| 6 | 7 | −0.022793 | 0.136030 | 17 / 23 | Missing |
| 7 | 7 | −0.019266 | −2.007120 | 0 / 17 | Wrong 432 |
| 7 | 6 | −0.012075 | 2.222113 | 0 / 0 | Exact 432 |

Reject reciprocal persistence. Only the repair survives. Audio 6 with
carrier 7 stops with 400 correct first-pass bits and 40 errors after
refinement. Word 10 quality 0.234012 falls below 0.25 and its two
decisions disagree. Exclude that discarded word. No complete first
pass or marker can be credited there. The other first passes are
exact through marker 432. No recovery calls or second-arm changes.

Relative to self, both crossed word 9 traces already have different
phase errors on symbol 0. The first combined decision difference is
at symbol 1 and first strongest-correlation index difference at 2
in both directions, zero based. Across 40 symbols the latter index
changes 8 and 9 times, the combined decision 24 and 10 times on
audio 6 and 7 respectively. This does not identify a repair rule.

From [604q scratch](word604q-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/persist604x.py" "$PWD/wid0-exports" word604q persist604x`.
[Driver](persist604x.py) verifies self parity, prehistory, state and
word 9 grid. Compare loop[1,:,7] for phase error. Require exact counts
and numeric values within 0.000001. The measured run reused the
identical instrumented binary after adding explicit weak-stop parsing.

## Next diagnostic 604y

At native word 9 entry on both recordings force the other recording's
40 strongest-correlation indices (dn), combined decisions (dh), then
both. Keep correlations and soft metrics local. Require self parity,
reciprocal exact versus wrong transfer, unchanged first passes, EOM
432 and unchanged second arm. Check the 17 positions separately.
This paired state is privileged and cannot serve as a receiver.
