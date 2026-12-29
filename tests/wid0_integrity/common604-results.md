# 604 · Is shared training sufficient to protect the first word decision?

December 29 · Sindri · P0 I03, I01 · preliminary diagnostic. Reject
the common-symbol coherent score. All five damaged words favored
refinement. No new receiver or recovery credit.

[Export analysis](lineage603-results.md) identified four +8 dB wrong
deliveries with no recovery calls. [Capture](common604.py) requires
both arms to match normalized exported outputs on local x86_64 with
explicit draw order, checks the six-bit rotation and reconstructs
delivered bytes. Controls are the four longest exact −3 dB zero-call
cases per architecture after excluding batch 0, ties by lowest seed.
Eight cases, five genuine repaired payload words across three seeds.
These selected contrasts confound SNR and outcome.

[Score](support604.py) compares the two re-encoded digits at each
disagreement. Estimate complex gain per active finger only from shared
digits within ±8 symbols using the receiver's triangular weights.
Sum real projections of first minus refined on that gain, excluding
the scored position. This holds out the changed symbols from gain
training, though both decisions depend on the received block. The
direct loop and matrix sums agree within 1e−10 absolute plus relative.
Every disputed symbol had at least one shared neighbor.

| Seed | Block | Errors first → refined | Shared | Score | Energy votes for first / disputed |
|---|---:|---:|---:|---:|---:|
| 4810427 | 1 | 19 → 7 | 20 | −45 | 13 / 20 |
| 4810483 | 3 | 0 → 25 | 16 | −6273 | 24 / 24 |
| 4810561 | 5 | 0 → 21 | 10 | −75 | 30 / 30 |
| 4810561 | 6 | 0 → 11 | 18 | −3403 | 22 / 22 |
| 4910396 | 2 | 0 → 22 | 24 | −3648 | 16 / 16 |
| 4910396 | 3 | 0 → 21 | 11 | −936 | 29 / 29 |
| 4800394 | 7 | 14 → 0 | 23 | −3623 | 8 / 17 |
| 4800703 | 1 | 14 → 0 | 27 | −1990 | 7 / 13 |
| 4800703 | 10 | 22 → 0 | 26 | −2610 | 5 / 14 |
| 4800703 | 11 | 24 → 0 | 22 | −2840 | 5 / 18 |
| 4901554 | 7 | 8 → 0 | 26 | −1209 | 7 / 14 |

The noncoherent contrast uses the recorded pre-update finger mask.
All 121 disputed digits on the five damaged words favored the first
decision by strictly positive energy. This is an exploratory result
with substantial selection bias. The digits are correlated.

## Reproduce

From [603 setup](lineage603-results.md#reproduction) with order523 built
in a fresh private directory, GCC 14.2 and NumPy 2.3.5, run

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/common604.py" "$PWD/wid0-exports"
python3 -B "$PYTHONPATH/support604.py"
```

## Frozen 604b screen

Compare factor 2 stock against scratch only, no P, no endpoint
selection. After native recovery, only in nonweak SHORT 40-bit words
that never invoked recovery, retain the first decision if its digit
energy is strictly higher at every disagreement, with at least one
disagreement. No truth, seed, SNR or EOM in this rule. Do not alter
weak stops, the recovery path, tracking or masks.

Require all three selected repairs, unchanged 4810427, preservation
of eight exact controls and the exact 4806902 stock repair. Test
disjoint seeds 29120301–304 using the dual-path settings and explicit
draw orders of 4810427, 4810483, 4810561, 4910396 respectively.
For each seed use +8 dB, −3 dB, +8 dB with a phase-continuous +10 Hz
carrier excursion confined to the second payload word and −3 dB
filtered noise alone. The excursion is diagnostic stress only.
Require at least one independent exact gain on an unmodified channel,
zero lost exacts, new or changed wrongs, lost deliveries, endpoint
changes or noise accepts anywhere. Stop on first harm. A stress-only
or selected-only gain is inconclusive. Submit only a passing candidate
for native ARM64 validation. No large local panel.
