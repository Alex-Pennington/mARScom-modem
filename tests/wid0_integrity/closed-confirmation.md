# WID 0 SHORT closed-path training • 2026-12-22

**Do not advance.** The [prespecified confirmation](confirm_closed.py) required gains on two or more independent seeds with no losses, newly wrong deliveries or high-SNR regression. Only seed 4590029 improved. Ordinary factor 2 remains unchanged.

## Local confirmation

48 fresh seed clusters (4590001–4590048), four filtered Moderate conditions, 192 matched cases. Counts show exact / wrong EOM / missing. Closed training changes only the codeword used to estimate neighbouring symbol gains. The descriptive energy arm adds half-weight energy when the original and closed first-pass paths agree.

| SNR, Hz, ppm | Stock | Closed training | With energy |
|---|---|---|---|
| −3, +75, +20 | 30 / 1 / 17 | 30 / 1 / 17 | 31 / 0 / 17 |
| −3, −75, −20 | 29 / 4 / 15 | 29 / 4 / 15 | 31 / 4 / 13 |
| −3, 0, 0 | 28 / 5 / 15 | 29 / 4 / 15 | 29 / 4 / 15 |
| +8, 0, 0 | 48 / 0 / 0 | 48 / 0 / 0 | 48 / 0 / 0 |
| Total | 135 / 10 / 47 | 136 / 9 / 47 | 139 / 8 / 45 |

Primary gain +0.52 percentage points, paired percentile 95% interval 0 to +1.56 points (10,000 resamples of 48 complete seed clusters, RNG 4590999). One wrong became exact. All remaining statuses matched. This does not establish reliable gain or safety on rare failures. The energy arm gained five but lost one exact delivery. At negative offsets seed 4590026 block 7 went from correct to 17 wrong payload bits.

## Mechanism and development evidence

On seed 4570002 block 0 the initial training sequence had 21 incorrect dibits out of 40. Substituting transmitted dibits solely for gain estimation still left 26 payload errors in the post-update mixed arm. Stock was exact. Training contamination alone cannot account for that regression. On the only confirmation rescue, block 4 had fewer training dibit errors (18 to 14) despite more initial bit errors (19 to 28). Final errors went from 20 to zero. Test the effect of where the wrong training symbols fall relative to the estimate, rather than assuming total errors rank path quality.

The separate 24-seed pilot had 73/4/19 stock versus 75/2/19 closed. Both rescues came from seed 4580007. Do not pool these results with confirmation. The energy variant lost an exact case in both panels. No operational change.

## Reproduction

From a fresh generate.py build directory with scratch/b2 and bench.cpp, run rescore.py to prepare rescore-build as in rescore-results.md, then training.py, path_panel.py, confirm_closed.py and path_check.py using Python 3. Preserve separate output files. Only training.py diagnostics inject true dibits. Both validation builds exclude that hook. Rows are ordered stock / closed / energy. Verified distinct complete task grids and standalone stock status on all changed rows plus one seed per cell (7 pilot, 10 confirmation). For traces use training.inspect((4590029,-3,0,0)) and training.inspect((4590026,-3,-75,-20)). Confirmation JSONL SHA-256 3e435a5102e805c2b9d58a5bd8e35e79cc31fc807d2a20f54c0b12886b93498a.

[Cluster issue #34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) covers the earlier stability veto on fixed inputs. Its architecture checks cannot confirm these later native experiments.