# 612 — Disjoint slow physical direct-path fade controls

**Decision (December 26, 2026): no fresh exact native recovery overwrite found. Slow path fading gives a separate non-delivery mechanism; a held positive score does not certify an exact payload. No candidate or recovery-policy change.**

The prospectively fixed four fresh seeds in `slow612.py` use six 40-bit WID 0 payload words, independently generated payload and noise, physical echo lags 10/14 samples, echo amplitude .65/.80, SNR -10/-12/-13/-14 dB. Pair base with +6 dB cleaner same-noise, slow direct-amplitude envelope (1→.18 over one word, hold one word, return over one word), phase-only (π/2 at peak, same envelope) and pure-noise null. No receiver configuration, candidate selection, or search changes. Analyze the exact same 603 trace-disabled/enabled pairs and prior-state comparisons as 607. Truth applied after receiver; no ranking or threshold optimized.

| Arm | Independent seeds | Exact | Completed EOM | Wrong completed EOM | Recovery calls | Changed words |
|---|---:|---:|---:|---:|---:|---:|
| Base | 4 | 3 | 4 | 1 | 3 | 1 marker |
| Cleaner | 4 | 4 | 4 | 0 | 0 | 0 |
| Slow amplitude | 4 | 0 | 0 | 0 | 3 | 1 payload |
| Phase only | 4 | 3 | 4 | 1 | 5 | 1 marker |
| Noise only | 4 | 0 | 0 | 0 | 0 | 0 |

20/20 observation trace/output identity. All 8 fade/phase comparisons have identical prior state and changed target observations versus base. The four noise nulls acquire but give **zero EOM/delivery**. Compared with base, cleaner inputs gain 1/4 exact; amplitude loses 3/4 exact and no new wrong EOM (four non-deliveries); phase gives zero gains/losses and no new wrong EOM. Both base and phase of one seed (6120104) emit a complete 240-bit wrong payload with the same five wrong bits in the fifth word, not changed by recovery; a sixth-word refinement is exact and marker recovery changes. These are two related observations from one independent cluster, not two independent mechanisms.

The only changed payload is slow-amplitude seed 6120103, second word, 20→24→22 wrong bits (first/refined/final). It remains wrong in a non-delivery; correct candidate absent from the scored list (rank -1, 1,537 ranked); full .115056→.123121, earlier training .148046→.168245, held −.012656→+.003597. This is a further positive held preference for a wrong selected word, not an independent beneficial exact overwrite. Held scoring follows full-data selection. Do not set a threshold from it. Two other fade calls and six phase/base payload calls keep already exact refined words (two phase and one base had zero first errors; no change); committed-word errors and endpoint assessed separately. The 611 selected retained 17→0 positive remains real, and the 607 overlap remains unresolved. No broad veto or score sign gate.

**Next test:** do not repeat the 607/612 families or private control. Advance P0 C85/I08 independent known-probe residual against native predicted variance and lost flags, with disjoint true-short/long and misleading-marker twins; preserve B2/B3 rescue, all exact controls, 49/25/21 identities and all integrity guards. W0 still needs a truly fresh beneficial native overwrite and independent target-time path support. Revisit with a distinct frozen weak-path geometry (e.g. slowly changing relative secondary delay with bounded fractional delay and fixed direct path), not a tuning sweep; do not choose disputed words without held-out validation.

## Reproduce

Linux x86_64 GCC 14.2.0, -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5, SciPy. Fresh output directory; no private fixtures required.

```sh
python -B tests/wid0_integrity/slow612.py --root . --out /tmp/slow612
# --prepared /tmp/benefit607 optionally reuses the identical 603 observation build.
```

20 paired observations, not an acceptance panel or deployed error probability. No production change, proposed gate, breakthrough issue or ARM submission.
