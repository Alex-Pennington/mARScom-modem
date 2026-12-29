# 1012 · Both intact controls select the exact first word through the full tie

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2e3b02dc4e53d62235dc3437d33cd481825efdf6/SINDRI_STATUS.md)

**Preliminary.** Including the complete third-cost tie resolves
the two intact cutoffs on the [1003 inputs](fresh1003-results.md).
Both choose the exact first word. This post hoc diagnostic does
not change the [1010 decision](replay1010-results.md). The noisy
10030101 list still lacks the right answer. Neither a receiver
candidate nor a validated gain follows.

| Intact seed | Errors at native ranks 1–5 | Selected rank | Margin | Timing error, samples |
|---|---|---:|---:|---:|
| 10030101 | 0,1,1,2,2 | 1 | 156663880932 | 0.000724 |
| 10030102 | 0,1,2,2,1 | 1 | 156666108169 | 0.000724 |

The two noisy cutoffs were unique. Combining their existing
outcomes with this exploratory rule gives three exact choices
and one wrong versus two exact and two wrong rolling outputs.
One wrong becomes exact, no exact becomes wrong and one stays
wrong with 24 bit errors. The rule was adjusted after seeing
these controls. Only two independent seeds were used. Keep the
integrity veto. Do not enlarge lists to chase a known answer.

## Reproduction

Use [1003 setup](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/ties1012.py "$D" "$FRESH"
```

[Driver](ties1012.py) checks the intact waveform hashes, counts
all paths through the cutoff, retains five per state, re-encodes
the five distinct winners and verifies their costs independently.
Require the original [958 timing windows](sample958.py) on all
ten template pairs for each signal, exact ranks, residual gaps
within one and timing errors within 0.000002 sample. No new
receiver, submission or acceptance change.

The separate [WID 0 ramp finding](../../wid0_integrity/ramp603b-results.md)
remains open. Check the training comparison first if unclaimed.
Do not repeat the ramp panel.
