# 725 · A lower gain limit helps at .40 but leaves .30 residuals

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/cc204a169649a1a8d5bffa9a7c841b4d2b95a592/SINDRI_BACKLOG.md)

**Reject both fixes as complete solutions.** On retained [724](hold724-results.md)
observations the combined rule restored five more payloads, with
three still wrong. At zero floor every one of nine remained wrong.
These are estimates for the first block only. None entered a receiver
or changed EOM. All inputs were previously observed.

[Fit](lower725.py) both streams independently at .01 spacing and
maximum .02 change. Lower the minimum gain from .50 to .25, leaving
the cost and two-thirds fixed-tap weight unchanged. Cross-check
the .50 traceback against 715 at every position. Separately retain
the common raw decision where the raw branches agree and both fitted
gains are at least .90. Compare with and without this rule.

| Minimum | Keep agreement | 724 wrong bits | 724 fully restored / 16 | New symbol errors | Zero-floor wrong bits |
|---|---|---:|---:|---:|---:|
|.50|No|72|8|1|599|
|.50|Yes|71|8|0|599|
|.25|No|7|13|1|431|
|.25|Yes|6|13|0|431|

All variants preserved the 12 exact controls on 724 and restored
56 of 56 damaged payloads on the other 119 nonzero-floor and control
inputs. No exact losses or short tail changes. At 7240104/.30
symbol 145 both fits still give gains .92 and .98. Keeping raw
agreement restores 45 instead of 37. The remaining errors on .30
were one bit at 89 on seed 7240101, three bits at 89 and 91 on
7240102, and two at 88 and 89 on 7240104. The remaining seed,
7240103, was exact at .30. Next distinguish residual gain estimation
error from geometric limits under shifted dips. No veto or submission.

## Reproduction

Retain [722 inputs](blend722-results.md#reproduction),
[723](hold723-results.md#reproduction) and [724](hold724-results.md#reproduction).
The original first three 719 seeds used exact intact controls before
the observer emitted XOR masks. Allow only those legacy rows without
a mask and still require symbol locations and bit counts.

```sh
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/lower725.py" . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724"
```

Require exact counts. Within each group, rows follow the table order.
Columns are inputs, remaining wrong messages, wrong bits, full
corrections, lost exacts, new wrong symbols and changed tail symbols.
