# 623 — Terminated whole-message optimum also prefers the wrong 75L bits

**Decision: reject finite traceback / unsigned reliability sign mismatch as the cause of the two examined wrong-good deliveries.** [Frozen plan](trellis623-plan.md) and [driver](trellis623.py) at `fdec512a3c15832bd9ffb0d23c1a95e5e03fe3d2`, actual native source c742cd545d02e58e4d5e42a8aeceaa887a60440d, no RX mutation. Four deliberately selected existing rows (not independent rate estimates) and six fresh distinct waveforms (two independent seed groups). Native old per-case reports 4/4 exactly match the committed PR86 report; all 10 native scored extents 7552 coded bits, 3776 info bits, true EOM 3600. Two fresh groups verify identical wanted/noise hash and speech draw within each group; same total added interference power by the native normalization, distinct rendered fingerprints. No fresh native wrong-good.

Independent DP exhaustive units 16/16 (each 16 valid terminated paths). 37,760/37,760 signed-margin magnitudes agree exactly with native absolute reliability. Native rounded unreliable sum independently matches 10/10 within 0.5% relative. Every native reencode inverts exactly; every native path and replayed finite-lag path and global best terminated path are bit-identical, with zero score gap and terminal zero. Every payload bit has strictly positive max-log margin, including all 14 known accepted wrong bits. No ties, negative margins, changed bits or changed EOM. This does not assert equivalence on unobserved cases. The native scorer is operating on actual scored extent, not necessarily all original traceback context.

| Seed/arm | Native / global wrong payload bits | Smallest signed margin over payload | Wrong-bit signed margins | Native gate unreliable sum (independent) |
|---|---:|---:|---|---:|
| 11499 voice −25 | 12 / 12 | 70 | 70–148 | 0.000950900 |
| 10083 matched exact | 0 / 0 | 458 | — | 5.479e−25 |
| 11524 voice −25 | 2 / 2 | 38 | 38, 38 | 0.0173034 |
| 10070 matched exact | 0 / 0 | 696 | — | 1.143e−37 |
| 6230101 clean | 0 / 0 | 1336 | — | 5.100e−72 |
| 6230101 full −28 | 0 / 0 | 448 | — | 2.944e−24 |
| 6230101 envelope −28 | 0 / 0 | 426 | — | 4.488e−23 |
| 6230102 clean | 0 / 0 | 1336 | — | 6.767e−72 |
| 6230102 full −30 | 0 / 0 | 302 | — | 3.720e−16 |
| 6230102 envelope −30 | 0 / 0 | 252 | — | 7.422e−14 |

Selected old native and shadow 2/4 exact, 2/4 wrong accepted; fresh both 6/6 exact, paired gains/losses/new wrongs zero. This is **not** an acceptance panel or an independent improvement. 617's single old cap96 shadow correction remains a selected observation, not a decoder candidate. All eight published T5 wrong-good rows have no-excise misses, so global excision disable is not evidence of a solution.

Next distinct I13 test 624: on the two verified wrong-old and two matched exact controls, instrument actual selected Profile::finish code-order word and per-set WalshRake metrics (four word energies and pre-update noise/tap weighting), with exact interleaver inversion and native charged code/quality identity. Separately instrument excision spectrum removed/retained where supported; compare same-input native excised vs diagnostic unexcised per-set observations **only where acquisition/extent alignment verifies**. No truth-dependent selection; truth reveals actual codeword/bit-support differences only after native paths captured. Require each native soft decision replay exactly (or explicitly distinguish coherent retries), map whether wrong chosen codeword receives strong support before quantization, and distinguish suppressor damage from wrong-energy/RAKE attribution and missing alignment. Two new disjoint seed groups with fresh matched clean/speech controls if instrument validation passes. If high wrong-energy support is present before quantization and cannot be separated with independent exact controls, reject guard proposal; next independent pilot/known-reference temporal support or move to prioritized C85/I12. No repeated 617/619/623 panel, no gate or default change. Underlying I13 stays open.

## Reproduce
Follow [frozen plan](trellis623-plan.md) with Linux x86_64 GCC 14.2.0, Python 3.12.16; fresh output directory. Expected 10 complete path reports, 4/4 old native field identities, two paired fresh fingerprints and counts above. The diagnostic's independent value is rejection of this mechanism on selected cases, not a breakthrough. No private data, raw traces, Pi submission or public issue.
