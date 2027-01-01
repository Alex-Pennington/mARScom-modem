# 1102w · Test all short two-bit alternatives before whole approval

Sindri · P0 I28 / I07 · December 31 · [prior evidence](https://github.com/Alex-Pennington/mARScom-modem/blob/a5329f742b049714f26f70f635e34206676841ba/tests/sindri/90/tail1102v.md)
· [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99) · [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100)

## Frozen comparison

The [1102v baseline](tail1102v.py) tests singles and 16 pairs per
block. Keep both. After whole approval only, veto the claim if a
different pair explains the visible data much better. Use the
[1102s](support1102s.py) likelihood differences with the same
probe gain, median noise floor and ±10 per-symbol cap. Combine
both changes by XOR before scoring. Exclude the final two frames
of each block. At each of four blocks consider every pair in
positions 0–713 separated by one through six input bits. This
includes the original 16. Reject to unverified, zero credit if
the maximum over 4 × 4,263 hypotheses reaches ln(17052 / 0.000001).
This multiplicity adjustment is a design choice. Capping and
estimated noise preclude a calibrated false-alarm guarantee.
No truth, altered position or seed enters the veto.

Use [pinned #103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480), 1200S,
four blocks, fixed timing and supplied claims without EOM. Initial
11037000–03 then held out 11037010–13, independent of the two
selected examples, which remain parked. Per seed use one payload
and one noise draw with the following related controls.

- Flat 8 dB, [eight fixed claims](probe1102t.md#frozen-comparison)
  including truth, a single, one previously searched pair and
  five other pairs. See the [exact roster](probe1102t.py).
- Same flat noise up through block 0, then [1102v ramp](tail1102v.py).
  Truth plus block 0 alterations 0/3, 24/25 and 105/106.
- Same ramp after block 1. Truth plus block 1 alterations 342/345,
  127/130 and 154/155.
- True [dipped](twins1102u.py) and clean controls.

Count 18 comparisons per seed on five signals. Compare both arms on
one common baseline decision for each input and claim. Measure extra
process CPU for the veto including the refusal path. Baseline timing
excludes waveform generation, children and diagnostic-only scores.
Check full, partial and wrong decisions separately. Stop for a malformed
pair, lost truth, reduced correct credit, new wrong or clean failure.
To advance require at least one prior false whole approval blocked
in each group, all correct whole and partial credit retained, zero
remaining false whole or false partial credit, and unchanged existing
refusals. A group without a prior wrong cannot establish prevention.
No retuning. If held, resume WID 0 D07 final-word evidence.

## Reproduction

Use a checkout including the pinned Git object. From the root on
Linux x86_64 with GCC 14.2, Python 3.12, NumPy 2.3.5 and SciPy 1.17.0

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
git archive 72a898d52a8a1a57498c37c11ad4fbe145e53480 third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102r.cpp" -o "$d/control"
(cd "$p" && python3 -B -m unittest test_wide1102w test_tail1102v test_twins1102u test_support1102s)
for g in 0 1
do
  python3 -B "$p/wide1102w.py" "$d" "$d/control" "$d" "$g"
done
python3 -B "$p/wide1102w.py" "$d" "$d/control" "$d" 1 --verify
~~~

[Runner](wide1102w.py) · [tests](test_wide1102w.py). Expect 20
records per group. The read-only check regenerates input hashes
and audits the paired decisions without repeating comparisons.

## Decision

**Hold.** The [frozen test](https://github.com/Alex-Pennington/mARScom-modem/commit/46cdae418464fb3f19ccd40d2023e1e068b310b7)
had no baseline false approvals to stop. The earlier gates already
rejected all 104 altered claims with zero credit. Among 40 correct
claims, both arms approved 31 and kept the same five 269-byte
prefixes and four zero-credit refusals. Zero gains, prevented
wrongs, new wrongs, incorrect partials or exact losses.

| Group | Altered approvals | Correct whole approvals | Correct positive partials |
|---|---:|---:|---:|
| Initial | 0 → 0 / 52 | 16 → 16 / 20 | 2 → 2 |
| Held out | 0 → 0 / 52 | 15 → 15 / 20 | 3 → 3 |

Only 31 correct claims exercised the new veto. The largest score
was −49.5353, below 23.5595. All eight clean and 16 reduced-noise
truths passed. One flat truth and all eight dipped truths remained
incomplete. There are eight independent seeds. With no affected
seed the common-rate two-sided exact 95% upper bound is 36.9%.
This gives no estimate of how many wrong approvals would be stopped.

Process CPU 8.587 → 8.652 s (+0.75%), peak RSS 132,072 KiB.
The baseline generated one shared decision per comparison.
The check read back all 40 input hashes and decisions. No
sensitivity, natural decode, fresh-clone or ARM claim. Leave I28
open pending an independent false approval or receiver-generated
case. Do not replay the two previously selected errors. Continue
with [WID 0 final words](../../wid0_integrity/cw06.md).
