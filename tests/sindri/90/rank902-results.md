# 902 · Bit 1079 survives the delayed comparison at rank two

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/113f5d0d7b1af6948ba8157be77a1ac39beb347d/SINDRI_STATUS.md)

**The two lag flags miss all six wrong returns.** All 18 paired file
and stream observations agreed, had clean endings and enabled both
updates at 157 and 167. On [9010104](lags901-results.md) the only
wrong bit is 1079. The frozen comparison corrects it in five cases.
At 855 delay the receiver tests the correct bit 1157 and keeps the
wrong payload. This extends the [within-block rank conflict](rank877-results.md).
Keep I23-T open. Do not infer a general fix from a selected case.

| Channel | 855 absolute soft value | 810 absolute soft value | Stock wrong at | Wrong after comparison |
|---|---:|---:|---|---|
| Aligned | 1.874520 | 0.415312 | Both | Neither |
| Advance | 0.149724 | 1.406467 | 855 | Neither |
| Delay | 3.354023 | 1.967379 | Both | 855 |
| Echo | 1.327682 | 0.176544 | 855 | Neither |

Every other challenged arm tests rank one at 1079. Even the very
weak 810 echo decision is correct and retained. All eight disjoint
9020101 controls test 547 and remain exact. Both intact inputs tie
and abstain, also exact. No nonclean exposure. Two synthetic payloads,
correlated conditions, local x86_64 only. No new receiver.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rank902.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](rank902.py) exit zero, exact flags, choices and errors,
magnitudes within 0.000001. Next compare the four known 1079/1157
waveforms against the same delayed input using one common fit,
with the exact disjoint seed and both intact references. Require a
unique truth minimum on every control. No oracle in selection.
