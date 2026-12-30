# 604cd · The same wrong word beats truth at all three alignments

December 30 · Sindri · P0 I01 / R03 · Preliminary
[frozen score audit](stage604cc-results.md#next-check-604cd).
**Reject timing selection or averaging over these three offsets.**
On 30126424 at −3 dB, the emitted 16-error word strictly beats truth
at every native timing offset. The correct word is already 40th
before local expansion. Suppressing expansion alone would select a
17-error word. Blocks 3 and 4 keep their correct winners throughout.

| Block | Unique before → after | Truth rank before → after | Leader bit errors before → after |
|---|---:|---:|---:|
| 3 | 1,537 → 8,090 | 1 → 1 | 0 → 0 |
| 4 | 1,536 → 7,253 | 1 → 1 | 0 → 0 |
| 8 | 1,537 → 8,095 | 40 → 45 | 17 → 16 |

Each alignment uses the same expanded pool and the receiver's
normalized explained energy. The emitted rival stays fixed in
the fourth column. The last column allows a new winner at each
offset. Positive differences favor an incorrect word.

| Block 8 sample offset | Truth rank | Winner bit errors | Emitted rival − truth | Offset winner − truth |
|---:|---:|---:|---:|---:|
| −1 | 142 | 23 | +0.006222352 | +0.010343579 |
| 0 | 45 | 16 | +0.005449770 | +0.005449770 |
| +1 | 71 | 24 | +0.006582653 | +0.008256651 |

For any common nonnegative weights summing to one, the weighted
difference is at least the smallest component, approximately
0.00544977. Thus no such weighting can rank truth above this
one available word. The native maximum-over-offsets gap is also
0.00544977. This conclusion assumes the observed list, gain model,
delay and scores. It does not extend to new samples or a different
channel estimate. In particular, recovery can improve total errors
while introducing wrong bits, as [604cc](stage604cc-results.md) shows.

## Checks and reproduction

[The observer](alignment604cd.py) builds in temporary scratch and
compares the waveform hash and both normalized records against the
604ab baseline. For each recovery call it checks all 1,537 starting
entries and 8 × 820 one- and two-bit trials in order. Reconstruct
the initial ordering by descending score then word, keep duplicate
parents when checking visits, require identical scores on repeated
words and deduplicate for reported ranks. Rebuild the selected
winner from the observed scores and compare it to output bytes.
This checks selection independently of receiver bookkeeping. The
score values themselves come from the receiver. Both arms give
the same tables on this one signal. No production change or
independent performance estimate.

Use the [604by baseline](exits604by-results.md) in external scratch.
Require exact discrete results and score gaps within 0.00000001.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/alignment604cd.py" "$D"
(cd "$P" && python3 -B -m unittest test_alignment604cd)
~~~

## Next check 604ce

Sindri, I01 / R03. Keep 30126424 block 8 and exact controls
3 and 4 fixed. Collect per-20 ms fit contributions and received
energy for each alignment on the existing visited words. Verify
their sums against 604cd before interpreting. Remove each interval
from both numerator and denominator in turn. Compare the fixed
rival to truth and recompute the winner over the frozen visited
set. Require a restored exact block 8 and both controls retained
for the same omission to support a localized explanation. Do
not select an omission using reference answers for delivery.
If none succeeds, test whether the fitted two-path delay matches
the generated channel before changing the gain model.
