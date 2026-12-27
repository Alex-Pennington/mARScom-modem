# 609 — Same-rate interleaver error and causal signed-probe continuity

**Decision (December 26): reject the tested causal six-sign chain as a mode admission rule; no native corrective-override positive in this panel.** Moving from a fixed F8 long-horizon forecast to successive short-horizon signed predictions does not recover the missing positive coverage. No receiver change. Advance I08 native pass confidence rather than tune on these seeds.

## Bounded, fresh, paired test

Four new clusters (6090101–6090104), each with short/long first transmissions, truthful header, partial impairment (first 7 of each 13 D symbols replaced by the alternate header's D symbols), and full misleading legal header (all 13). Only interleaver differs between true and alternate modes: 6400S→6400L (AWGN), 6400S→6400M (Poor), 3200VS→3200US (AWGN) and 3200VS→3200L (Poor), nominal setting 36 dB; two null-successor and two actual-successor groups. True-long arms include six first-burst mode code probes, no inner marker. Each seed and length preserves payload, join, sample count and reference hashes across the three header renderings; all 16 altered waveforms have changed rendered hash. 24/24 trace-off/on identity with reference and waveform hashes; 2/2 old 6000201 target rows and hashes reproduce 605. The alternate D symbols are deliberately incorrect physical fixtures, not production changes.

Fit each probe on the first 20 known symbols with free complex channel gain; hold 9 final samples after a guard. Anchor on known F7 sign and require F8 positive. From the previous signed fit, pick current sign using fixed early training prediction and require held fixed prediction, current local fit and held fit all >=.40, with native timing step <=2 T/2 samples. Current sign is independent of the expected mode but evaluated on native grid/lock, not fully independent timing. Stop the chain at first failure; do not reacquire, refit held bridge or impute signs. Truth of first extent and payload only in scorer. No override or delivery gate uses the trace.

| Header arm | Exact firsts /8 | Clean exact firsts /8 | Exact clean real successors /4 | Wrong clean / extra clean |
|---|---:|---:|---:|---:|
| Truthful | 8 | 6 | 2 | 0 / 0 |
| Partial | 4 | 4 | 2 | 0 / 0 |
| Full | 0 | 0 | 0 | 0 / 0 |

Two AWGN partial groups still read the truthful header on both lengths, rather than the intended alternate. The two Poor partial groups read a wrong legal header (one long third mode); all eight full-header arms read the designed wrong mode. Across six **actual wrong-header true-long** rows the native frame-14 rule makes **zero correct overrides** and the shadow chain has zero complete six-sign correct codes. Four of four truthfully read AWGN long arms (two truthful plus two partial) qualify all six; neither Poor truthful nor Poor partial long qualifies a code sign. For full AWGN alternate long 6090101, 4/6 true signs qualify before the lock/timing/phase break at probe 13; 6090103 qualifies 5/6 before probe 14. None of the nine held fall-through code signs is wrong. These are paired seed observations, not independent probability samples. No positive retention estimate for a corrective override.

| New false override | Initial header | Native alternative | Actual true first | Supported real / post-first code probes |
|---|---|---|---|---:|
| 6090101 full short, real 3200S successor | 6400L | 6400VL, 2/0 mismatches, unique | 6400S | 1 / 0 |
| Old 6000201 short, noise only | 6400S | 3200VS, 2/0 mismatches, unique | 6400S | 1 / 0 |

The new wrong mode remains an **unclean** miss, not a wrong-clean accepted delivery. All four truthful long firsts still select the true mode. No post-first probe qualifies in any examined chain, but the gate could not be qualified against a genuine native corrective override. A chain tied to native timing fails under deliberately wrong header and fading; do not infer true same-burst continuity from these results or use it to suppress all overrides. 6000201 earlier-marker long is still wrong clean despite three genuine supported signs in its continuation replay. Preserve all 49 probe /25 direct /21 stock primary identities; no full rerun and no accepted candidate.

## Reproduce

Linux x86_64 GCC 14.2.0, C++17 -O3, Python 3.12.16. Prepared source from 605. From repo root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B tests/sindri/85/continuity609.py --root . --out /tmp/continuity609
python -B tests/sindri/85/continuity609.py --root . --out /tmp/continuity609 --summarize
# optional --prepared /tmp/presence605 --old /tmp/presence605 for 605 identity
```

Public generator and scratch-only instrumentation; no raw trace, payload or waveform in Git. Next I08: end-to-end real native first-pass frames through all native B iterations with actual transmitted symbols, per-frame lost flags, estimated variance and true residual, matched strong/weak, short/long and null controls; no acceptance change. Leave same-burst and sign ambiguity open pending genuine corrective positives.
