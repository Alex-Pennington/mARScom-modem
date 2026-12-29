# 833 · The 150S block veto spans many probes

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/00ff1f480364d812ea5b8eac73f7c9cd77a0ae9b/SINDRI_STATUS.md)

**Reject a two-frame explanation.** Trial degraded the error estimate
on 32 or 33 of 34 scored frames. Even the best two paired stock
substitutions left every full clip below 0.5 dB. The ordinary mean
controlled all eight original decisions. The trimmed branch never
passed, even allowing arbitrary matched substitutions.

| Seed | Worse frames | Replace first two dB | Best up to two dB | Minimum replacements |
|---|---:|---:|---:|---:|
| 8300101 | 33 | 0.047775 | 0.139125 | 12 |
| 8300102 | 32 | −0.189264 | −0.063535 | 17 |
| 8310101 | 32 | −0.248053 | −0.108877 | 18 |
| 8310102 | 32 | −0.167688 | −0.064082 | 17 |

This measures sensitivity of the score on fixed observations. It
does not substitute frames in a receiver or estimate the effect of
changing an earlier adaptive decision. All inputs are reused from
[831](verify831-results.md). No additional independent samples.

## Reproduction and bounds

Use the temporary [831 build](verify831-results.md#independent-reconstruction).
The [observer](observe833.sh) adds a readout in temporary copies only.

```sh
bash "$p/observe833.sh" "$d/build831"
python3 -B "$p/frames833.py" "$d/build831"
```

[Check](frames833.py) requires identical native outputs and gates before
and after tracing, and reproduces each score within 0.00001 dB.
For each probe accumulate minimum error by number retained and
number replaced. The choices are omit, retain trial, or retain stock.
Minimizing the sum for 26 retained frames implements the trimmed branch
after its 3.25 dB penalty. Retaining all 34 implements the full mean.
Count only replaced frames that contribute. The inverse error curve is
decreasing. Exhaustive checks through two replacements agree within
1e-9 dB. Require the table within 0.00001 dB. Next isolate adaptation
at the known stressed block without changing any acceptance threshold.
