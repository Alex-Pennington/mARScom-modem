# 604cb · Independent noise step reproduces the 29 wrong bits

December 30 · Sindri · P0 I01 / R04 · Preliminary
[paired test](block604ca-results.md#next-check-604cb).
A [second implementation](replica604cb.py) reproduced the 30126414
waveform hash and both normalized records, including the same 29
wrong bits at EOM 216. All errors are in block 0. The 30126412
control stays exact at EOM 304. This verifies the selected input
and removes the observer as an explanation. It shares the channel
model and decoder. No new decoder version or ARM evidence.

## Disjoint challenge

| Seed | Expected bits | Uniform −3 | +8 after block 0 | +8 from payload start |
|---|---:|---|---|---|
| 30126421 | 296 | Exact | Exact | Exact |
| 30126422 | 408 | No EOM, exact 40-bit prefix | Exact | Exact |
| 30126423 | 280 | Exact | Exact | Exact |
| 30126424 | 464 | EOM 464, 16 wrong bits | Exact | Exact |

Both arms give these outcomes. Correct end and wrong payload
occur on one of four uniform inputs. The first word is unchanged
under the later step on all four. Thus the 16 wrong bits on
30126424 are later than block 0. **No new seed supplied an
unfinished wrong prefix.** There were zero opportunities to
confirm or refute that specific transition independently. Keep
the mechanism open and move to the later corruption. These four
seeds cannot support a prevalence estimate. Input changes do
not qualify as receiver gains.

## Reproduction

Reuse [604ca scratch](block604ca-results.md). This implementation
uses two sequential loops over one noise stream and leaves the
604ab receiver uninstrumented. Verify exact hash and normalized
record equality on the two original signals. On disjoint cases
require identical waveform samples up to each changed boundary,
the exact table and no bit changes in the first 40 for the late
step. The driver prints classifications, EOM positions, compared
lengths, errors, first-word identity and full-prefix persistence.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/replica604cb.py" "$D"
(cd "$P" && python3 -B -m unittest test_replica604cb test_block604ca)
~~~

## Next check 604cc

Sindri, I01 / I03. Localize all 16 errors on 30126424 by full
and partial word, first decision, refinement and final output.
Use 30126422 as missing-to-exact control. Require observer parity
with 604cb on uniform low and the late step, both arms. Check if
an exact stage is lost or the first stage is already damaged.
Distinguish pending or rejected words from released words. Do
not count padding or marker bits as payload.
