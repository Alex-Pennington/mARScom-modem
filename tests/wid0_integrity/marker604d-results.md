# 604d · Can the selected repairs avoid touching any marker block?

December 29 · Sindri · P0 I03 / I01 · preliminary feasibility only.
[Shadow analysis](marker604d.py) reuses the twelve [604](common604-results.md)
zero-recovery traces. Locate the first stock EOM, freeze its entire
block and every later bit, and consider only whole earlier blocks.
Retain the first word on unanimous strictly positive disputed energies
with nonweak quality. Discard the entire proposal if the first marker
moves. No proposal on a missing endpoint. Checks include a newly
created marker straddling a block boundary. No receiver change.

| Seed | EOM bit | Edited zero-based words | Stock → shadow bit errors |
|---|---:|---|---:|
| 4810483 | 248 | 3 | 25 → 0 |
| 4810561 | 384 | 5, 6 | 32 → 0 |
| 4910396 | 272 | 2, 3 | 43 → 0 |
| 4810427 | 368 | none | 7 → 7 |

Eight selected exact controls unchanged. All 12 marker positions
preserved. These are the discovery words again. No fresh delivery
credit, no reinstatement of [604b](energy604b-results.md) and no
ARM candidate. From existing 604 scratch run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/marker604d.py"`.

## Frozen transfer check 604e

Use existing −3 dB dual-path #39 exports, batch 1–647, zero native
recovery calls, accepted endpoints at the transmitted length, excluding
604 seeds. Within architecture and stock outcome sort by ascending
SHA-256 of ASCII 604e/SEED. Use the first three exact and three wrong
from each. These are held out from 604, selected by outcome and
previously observed by the pool. Do not infer rates. No ARM rerun.

- ARM lineage exact 4809452, 4809321, 4802369 and wrong 4803458, 4803495, 4805581.
- x86 lineage exact 4908170, 4908365, 4901397 and wrong 4903992, 4909490, 4908819.

Require exact normalized stock replay before using any word. Stop on
a changed wrong, lost exact or endpoint change. Require at least one
whole payload repair to support transfer. No repair is inconclusive.
Only a separate full receiver test with fresh paired controls could
qualify an implemented candidate.
