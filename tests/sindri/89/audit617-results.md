# 617 — 75L false-success issue #89: independent record audit and local codeword diagnosis

**Preliminary diagnostic, no deployed change.** [Modem issue #89](https://github.com/Alex-Pennington/mARScom-modem/issues/89), [merged PR86](https://github.com/Alex-Pennington/mARScom-modem/pull/86). The published aggregate is independently reconciled from **all 5,200 committed public message records**, not from a repeat of the large panel. Source pin is `c742cd545d02e58e4d5e42a8aeceaa887a60440d` (recorded run 51937131962); records at merge `8441166b4dd64f29d19ceba52734959649945981`. The current research branch's m75_rx.h, m75_codec.h and m75_excise.h Git blobs match the actual study pin; the BER harness differs, so build actual pinned source. The native gate requires q>=10.5 dB, worst block>=6.5 dB, sum exp(-|L|/8)<=.07, and EOM for delivery. BER alone cannot establish a correct delivered message.

## Independent record reconciliation

Unique (case, seed) keys exactly match declared seed ranges; all 3,600-bit 75L and all 5,200 sync; totals agree with pinned summary. Actual payload bytes and RF/speech tape not in these records. 'Exact' at the source requires successful full payload byte equality, EOM and correct mode. Missing delivered bytes count as wrong in the BER harness; distinguish loss from wrong accepted.

| Case | Messages | Exact accepted | Success | Wrong accepted | Bit errors / bits |
|---|---:|---:|---:|---:|---:|
| +6 dB co-channel interferer | 2,000 | 1,989 | 1,989 | 0 | 19,737 / 7,200,000 |
| -6 dB co-channel interferer | 1,000 | 1,000 | 1,000 | 0 | 0 / 3,600,000 |
| +25 dB synthetic voice | 2,000 | 1,990 | 1,998 | 8 | 78 / 7,200,000 |
| No interferer | 200 | 200 | 200 | 0 | 0 / 720,000 |

The eight accepted wrong messages contain 34 wrong bits in total, 1–12 each; 10 messages corrupted, two rejected. All 2,000 T5 EOMs present. 8/2,000 = 0.4% of simulated messages, not field prevalence. The 75L source uses synthetic voice, no standard test tape. BER limit from secondary sources only; no compliance claim. T4 recovery remains separate R15.

**Reject an aggregate-quality-only cutoff.** Public rounded quality for the 8 false accepts ranges 12.1–13.6 dB, exact accepted 11.5–17.3. 712 of 1,990 exact accepted have rounded q below 13.6, 82 at 13.6, 794 at or below (39.90% of exact accepts); even before resolving rounding ties, 712 (35.78%) must be excluded to reject the highest-q wrong at a strictly greater true threshold. Eight wrongs have eight distinct quality-matched exact accepted controls at identical reported q; exact underlying q unavailable in aggregate records. Wrong worst-block mismatch .1056–.1556 and gate unreliability 2.33e-7–.0173 from native logged reruns (all below .07). Disabling excision is not a repair (1,753–1,851 wrong bits, no EOM, for these eight). No control worst-block or unreliability values in published exact records. Do not fit thresholds from the error-only log.

## Actual pinned native trace replay

Bounded **targeted instrumentation**: eight existing wrong-good IDs and eight distinct nearest-rounded-q exact controls (tie lower seed) only; no full rerun. Two disjoint prospective seed clusters 6170101/02, speech -25 dB vs no interferer, with trace off/on. Exact pinned C++17 source built from public commit with GCC 14.2.0, `-O2 -fno-fast-math -ffp-contract=off -D_USE_MATH_DEFINES` (CMake Release equivalents; CMake unavailable here). Linux x86_64. Existing `m75_ber --trace` provides native code-order soft bits, native re-encoded word and generated reference. No RX modifications. 16/16 predeclared published report rows matched all twelve fields (seed, mode, verdicts, error counts, quality/SNR/carrier and error string). 4/4 fresh trace-off/on stdout and stderr match, all four exact accepted. Recovered code trace length 7,552, including EOM and flush, all matched truth length. Soft-trace re-encode error total 90 coded bits across eight wrong native words (not payload errors).

Falsifiable test: use maximum local hard and weighted re-encode mismatch over fixed **64 and 128 code-order bit** windows; require complete separation between wrong and exact before proposing any gate. Ties fail, no fit, no truth in score. Pairwise wrong>matched exact 8/8 on each metric, but distributions overlap:

| Statistic | Wrong range | Matched exact range | Exact controls rejected by hypothetical minimum-wrong cutoff |
|---|---:|---:|---:|
| Max local hard 64 | .203125–.367188 | .132812–.203125 | 2/8 |
| Max local hard 128 | .164062–.273438 | .109375–.175781 | 1/8 |
| Max weighted 64 | .031038–.164098 | .008785–.035147 | 1/8 |
| Max weighted 128 | .020812–.093040 | .005608–.024684 | 1/8 |

All four fresh exact controls below the minimum-wrong cut, but matched retrospective losses already reject each standalone rule. All wrong-good seeds pass original gate; only two hard sign errors among fully saturated 127-magnitude LLRs across wrong-good traces, only one saturated hard bit supports the chosen *incorrect* re-encoded word over truth. A raw signal model for interference is not established by these counts. They suggest the soft evidence balance, not simply giant wrong LLRs, needs diagnosis.

## Fixed clipping ablation

Using only the 20 existing code-order traces, decode once at cap 127 (baseline) and at prospective fixed caps 96/64/32 with the pinned legacy Viterbi routine; compare re-encoded words and EOM marker. No receiver policy or native gate changes. 20/20 cap127 exact native re-encode identity. Cap96 corrects one wrong word (seed 11524, 10→0 coded errors), no damage on 12 exact words, no other changes. Cap64 also corrects 11524 but worsens 11052 (10→32). Cap32 corrects 11174/11524/11884 but worsens 11052 (10→38) and 11951 (12→18). All clips maintain EOM marker; a clipped trace is not a completed delivery. Reject 64/32; test 96 unchanged prospectively on new seeds below. No new breakthrough issue; known #89 covers defect.

### Prospective transfer of cap 96

Frozen four new clusters 6171101–04, -25 dB / -28 dB speech SIR and no interferer at same seed/payload, 12 rows. All 12 native exact accepted, 12/12 native re-encode identities and shadow cap96 exact codeword/marker identities; no fresh wrong accepted control, zero changes. This demonstrates retention on a small disjoint control set only. The original seed 11524 repair is a retrospective **coded-word** result, not a verified full receiver gain. No candidate passes preliminary acceptance; no ARM submission or production/default change. Across all observations cap127 native scored-word reproduction 32/32, 16/16 published target/control report matches, 16 fresh exact accepts (4 trace-off/on and 12 transfer); never infer general no-regression.

**Next I13:** stop aggregate/window cutoff tuning. Preserve cap96 as a *shadow* hypothesis only; test independent waveform-local speech/interference timing or level envelope at fixed wanted input against stable clean and onset-offset controls, actual re-encode/soft provenance, new wrong-good and independent changed-to-exact positive (not more random full-panel rows). Need separately validate complete payload/EOM and gate on original exact controls, and fresh public clone/regression/interoperability/ARM and live/cost before a release or breakthrough. If no independent positive, leave the issue open rather than promote the shadow. Next ranked C85 framing invariant/identifiability remains P0; I12 4800S baseline file false accept separately open. No NATO tape or independent waveform/private exports.

## Exact reproduction

Public source and committed synthetic per-message records only; no per-message raw traces or generated binary fixtures in Git. From a fresh public research checkout containing this report:
```sh
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
o=$(mktemp -d)
python3 -B tests/sindri/89/audit617.py --root "$PWD"
mkdir "$o/source"
git archive c742cd545d02e58e4d5e42a8aeceaa887a60440d third_party/m110-modem | tar xf - -C "$o/source"
s="$o/source/third_party/m110-modem"
g++ -std=c++17 -O2 -fno-fast-math -ffp-contract=off -D_USE_MATH_DEFINES -pthread -I"$s/src" -I"$s" "$s/api/modem_tx.cpp" "$s/api/modem_rx.cpp" "$s/test/m75/ber.cpp" -o "$o/ber"
g++ -std=c++17 -O2 -fno-fast-math -ffp-contract=off -D_USE_MATH_DEFINES -I"$s/src" tests/sindri/89/clip617.cpp -o "$o/clip"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/sindri/89/trace617.py --root "$PWD" --exe "$o/ber" --out "$o/trace"
"$o/clip" "$o/trace"/*.bin > "$o/caps.txt"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/sindri/89/holdout617.py --exe "$o/ber" --clip "$o/clip" --out "$o/hold"
```
Require exact case denominators/IDs, twelve original report fields, all original codeword reproduction and EOM/error counts, window metrics tolerance 1e-6 in equivalent native environment. If source-rendered results differ, do not silently substitute case identities. No private evidence. No whole-panel rerun.
