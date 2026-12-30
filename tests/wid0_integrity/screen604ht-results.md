# WID 0 Short · 604ht · preliminary paired receiver screen

December 30, 2026 · Sindri · P0 I01 / R03. Advance to ARM64
validation only. The cost increase and two residual wrong deliveries
exclude any recommendation for deployment.

## Change from 604hs

[604hs](screen604hs-results.md#next-check-604ht) skipped the
entire special branch, even after a measured zero delay left
refinement untouched. [604ht](kit604ht.py) admits that case to the
same [joint test](joint604hs.inc). Weak, pending and actual delay
recovery handling stay intact. For a disagreement, compare shared
proposals in compensated and raw correlations. Require the same
unique leader on both gain and phase in both views. Abstain on
a split or a tie within 1e-8. No truth, seed or position selection
in the receiver. Each [pair](paired604ab.cpp) shares one synthetic
waveform and scans for EOM normally. The stock arm uses the same
research threshold 2.0 and original refinement. No shipped changes.

## Observations

| Group | Inputs | Exact stock → trial | Wrong EOM stock → trial | Thread CPU s | Elapsed s | Peak KiB each |
|---|---:|---:|---:|---:|---:|---:|
| Selected 604hr | 6 | 2 → 4 | 4 → 2 | 6.713 → 32.402 | 6.730 → 32.527 | 92,468 |
| Disjoint signals and noise | 9 | 3 → 4 | 1 → 0 | 9.173 → 13.547 | 9.201 → 13.603 | 9,216 |

The second group contains seven signals and two noise controls.
Among four weak signals 39126404 went from ten wrong bits to exact
at bit 368. The other three retained the same 35, 15 and 0 bytes
without EOM. Both +8 dB inputs and the clean input stayed exact.
Both noise inputs remained empty without EOM. No pair changed
acquisition, identification, EOM state, endpoint or decoded block
count. Zero exact losses, new wrongs or increases in bit errors.
Each CPU and wall total is a single stock-first sweep. RSS is a
shared process high-water mark that can include launcher memory.
The two groups used different Python launchers. No incremental
memory estimate or real-time claim follows.

| Selected seed | End bit | Wrong bits stock → trial | Changed 40-bit word (zero based) |
|---|---:|---:|---|
| 4805684 | 352 | 19 → 0 | 2 |
| 4908586 | 240 | 45 → 23 | 4 |
| 4804745 | 272 | 6 → 0 | 4 |
| 4801625 | 264 | 0 → 0 | none |
| 4903594 | 456 | 17 → 17 | none |
| 4905346 | 192 | 0 → 0 | none |

The two word-2 decisions match [604hr](joint604hr-results.md).
4805684 had 35 proposals and a phase lead of 0.035374100864.
4908586 had 36 and 0.052027038869 but split on gain and retained
stock there. Its 22-bit improvement elsewhere still counts as
a wrong delivery. The two selected gains and one disjoint gain
give two-sided exact paired sign p values 0.5 and 1 respectively.
The selected cases informed development. Neither sample estimates
a field rate or establishes safe generalization.

## Reproduction

At this commit in a public research checkout on x86_64 Linux
with Python 3.12.16 and g++ 14.2.0, use the standard library
and C++17. The [build](kit604ab.py) uses -O2 and disables FMA
contraction. [Cases](controls604ht.py) include both explicit
draw orders. No exports needed. Require the exact error and
state comparisons above and phase leads within 1e-8. Costs vary.
All 520 WID 0 Python tests passed with the existing test dependencies.

~~~sh
cd tests/wid0_integrity
python3 -B screen604ht.py
OPENBLAS_NUM_THREADS=1 python3 -B -m unittest discover -p 'test_*.py'
~~~

## Next check 604hu

Sindri · P0 I01 / R03. Submit one ARM64 primary
marscom-modem/sindri-wid0-joint-arm64. Reconcile all 15 repeats
separately from independent weak, strong and null pairs. Use the
same threshold, draw order and input per pair. Require complete
receipts, reproduction of the exact gains, independent exact
improvement, no exact loss, new wrong, worsened payload, changed
endpoint, altered fragment or noise delivery. Report CPU, wall
and RSS separately. A verified adverse pair rejects the rule.
A missing receipt or lack of independent support blocks promotion.
Do not count a cleaner wrong payload as a recovery.
