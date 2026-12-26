# 584 — selected versus processed extent: exact replay, not safe admission

**Decision:** the selected B block extent correctly exposes a missed replay opportunity on 5821101, but unskipping alone does not resolve the integrity failure. A distinct fresh, normal first waveform with a pure-noise tail has a co-agreement/quality conflict. Retain all existing protections. No accepted changes to delivery, replay policy or production source.

## Falsifiable test and pairing

Starting public branch checkpoint `81b2b10087f48abcb44215c46eb0b67e8ab60b11`, use 582/560/557 synthetic native offline receiver and identical paired generator (normal transmitter, 36 dB AWGN/Poor, 300–2700 Hz filter). Linux x86-64, GCC 14.2.0, Python 3.12.16. The existing wrapper skips replay if the next acquisition is within half a block of the retained processed end except for dense/short cases. Diagnostic-only arm compares that end against the nominal selected block extent:

`start + (sync symbols + mode symbols + selected blocks × interleaver frames × frame symbols)/2400`.

Only if the original skip applies, B alone selected a different marker and a following acquisition is at least half a block beyond the nominal selected end, run the unchanged bounded same-start replay for inspection. **Never promote or veto** in this extra branch. The nominal coordinate does not prove waveform identity or completeness. Truth is used exclusively for reporting. Native detection and quality, all existing bounded replay criteria and original wrapper outputs are unchanged.

Target the new normal residual 5821101 and compare against the unstepped 582 row (two twins). Four disjoint seed groups 5840001/5840101/5840201/5840301 each have short/earlier-block twins: mixed mode AWGN, same mode Poor, modulated decoy Poor and pure-noise tail Poor respectively. Pair the eight fresh inputs with the original wrapper. Twins share seeds; no frequency estimator from this small enriched panel.

## Target 5821101: exact replay but conflicting hard streams

| Field | Observed |
|---|---:|
| Selected B clean first payload / truth | 6,864 / 7,432 bits |
| Start, selected nominal end, processed end / next sync | 2,413; 13,893; 24,225 / 24,302 samples |
| Actual synthetic join | 24,277 samples |
| B selected / A processed blocks | 1 / 2 |
| Replay same-start 6400S clean exact | 7,432 bits / 0 errors |
| Replay B/A shared hard-stream disagreement | 3,586 / 13,824 bits |
| Cross support raw / soft / inner sync | .040473 / .001304 / 0 |
| Existing eligible replay / veto | 0 / 0 |

The existing candidate mask confirms **only** full-payload agreement fails (mask 128; matching start/mode/variant, clean/EOM, length and block bound, nonoverlap, prefix and embedded marker all pass). The clean replay selects the bit-exact B word, but A and B do not agree, and the B-only veto is not applicable because both replay markers agree. This is not an independent payload check; earlier wrong candidate support tests still bound the decision. The additional branch preserves both target receiver rows outside CPU, including the clean exact following 3200S and the wrong shorter first.

## Disjoint paired controls and new residual

All eight fresh diagnostic rows equal their original non-CPU fields. Neither clean exact first nor following counts change (2/8 each; zero paired gains/losses); no extra clean, no newly wrong, one wrong first present in both policies. No fresh case uses the additional skip bypass. One genuine AWGN short followed by next sync takes the original skip with B-only and gap both false. The controls verify output isolation, not selective safety of a new admission rule.

On normal **5840301 earlier-block** with pure-noise tail, truth 7,784 bits and embedded marker at 216. Initial A/B both select the 216-bit marker, share all 6,912 hard bits and B zero fill; native first is clean, all 216 delivered bits correct. Existing replay already runs (no later acquisition), selects 7,784-bit exact payload, A/B agree on all 13,824 hard bits including zero fill, but replay is **unclean**. Candidate mask 2 (native clean/EOM/dense check; actual EOM true, dense false, clean false) is the sole blocker. Cross raw .066189, soft .001574, inner sync .202790. The ordinary same-seed 216-bit genuine short remains exact but unclean. No accepted noise-tail report. Keep native clean guard; exact hard agreement alone cannot justify changing it. Both 5821101 and 5840301 audit repeats preserve all prior non-CPU rows; rerun limited to each newly identified twin, no older six-panel repeat. The audit did not log the individual quality-gate predicates (raw/SNR/erasure/soft/probe signs), so their attribution remains open.

**Open C85 residuals:** the six from earlier research (five wrong and one veto), plus these two new distinct normal-waveform wrong exact-prefix truncations (seven wrong and one veto in the tracked research residual set). Not a newly introduced receiver regression. No frozen 49/25/21 panel rerun, independent transmitter, ARM64/live/interoperability or controlled CPU/RSS acceptance. Neither this nor 582 is a breakthrough. Next C85: instrument individual native clean-gate components of the already-existing exact-but-unclean 5840301 replay versus its true-short twin and earlier eligible clean replay, isolate actual failed field without relaxation; then independent fresh clean/unclean good/wrong controls if a measurable field-specific mechanism emerges. Preserve all 49 probe identities and all integrity guards. Alternate with W0 I01 archived wrong-payload provenance before any new geometry tuning.

## Reproduction

Use a clean public checkout of the commit containing this report, with its pinned helper/native inputs, and separate scratch outputs. Source and scripts only, no raw generated data in Git.

```sh
git clone --branch sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
git switch --detach <report-commit>
o=$(mktemp -d)
python3 -B tests/sindri/85/extent584.py --root "$PWD" --out "$o/run" --phase run
python3 -B tests/sindri/85/extent584.py --root "$PWD" --out "$o/run" --phase summarize > "$o/summary.jsonl"
python3 -B tests/sindri/85/extent584.py --root "$PWD" --out "$o/audit" --phase audit
grep -E '^(CASE|EXT584A|EXT584R|EXT584D|SCORE)' "$o"/audit/*.trace
```

Require all eight fresh non-CPU row comparisons (script asserts), target audit non-CPU identity, exact masks 128 and 2 on the same-start replays, exact bit counts and first/following identities; rounded cross support tolerance 1e-5 in equivalent native build. Audit masks: 1 identity, 2 clean/EOM/dense, 4 extension length, 8 block count, 16 extent, 32 prefix, 64 embedded marker, 128 agreement. The script's summary logs only extra-branch verdicts; regular replay audit entries are explicit in audit traces. Timing measured incidentally only, not a controlled performance claim.
