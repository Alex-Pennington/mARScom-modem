# 604n · Either suffix interval can restore the marker on the same wrong payload

December 29 · Sindri · P0 I03 / I01 · preliminary. Reject the
[final-interval-only hypothesis](suffix604m-results.md#next-check-604n).
Hold the prefix through sample 60030 fixed on 4804433 at +8 dB.
A and B designate additive streams 1 and 60410 before band filtering.
The split at 65151 is nominal. It does not isolate the receiver's
filter, phase or timing history.

| 60031–65150 | 65151 onward | Refined marker errors | Verdict | Evidence |
|---|---|---:|---|---|
| A | A | 19 | No EOM | 604m |
| A | B | 0 | Wrong at 432 | 604n |
| B | A | 0 | Wrong at 432 | 604n |
| B | B | 0 | Wrong at 432 | 604m |

Each initial pass had exact payload and EOM. The refined payload
had the identical 17 wrong bits in all four conditions. The missing
row compares buffered bytes, never a delivery. Both fresh exchanges
gave 12 blocks, no recovery calls and the same outcome class on
both arms. Changing only the earlier interval was enough even though
all original marker errors were carried by word 11. These are four
correlated controls on one synthetic recording. No release comparison
or estimate of risk. Keep the wrong EOM finding open.

From [604m scratch](suffix604m-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/marker604n.py" "$PWD/wid0-exports"`.
[Driver](marker604n.py) uses the [604l generator](window604l.py)
with a fourth noise region, checks both normalized arms against
independent waveform replay and compares actual error positions to
604m. Masks 11 and 7 in this four-region encoding correspond to
A/B and B/A in the table. Require both rows, exact first passes,
same wrong True for refinement, marker errors empty and first EOM 432.
The older three-region masks retain their original meanings.

## Next diagnostic 604o

Test whether the marker depends on accumulated receive state or
on the local observations where the two histories meet. Compare
A/A and B/A only. Find the first sample of bitwise-identical
remaining audio after 65151, and the first different timing,
carrier or finger state at word 11. Record first and refined
evidence on that word. Require the uninstrumented verdict and
all payload error locations unchanged. If the suffix samples do
not become identical before the word ends, measure the residual
and avoid claiming state-only attribution.
