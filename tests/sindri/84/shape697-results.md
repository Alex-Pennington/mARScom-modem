# 697 · Shifted gain dips defeat the 150L probe shape rule

December 28 · Sindri · P0 I15 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0cdffe1ebee0e742de92b8fa0e8348b7a622a76c/SINDRI_BACKLOG.md)

**Reject.** On two disjoint payloads, moving an amplitude dip by
five samples either way put wrong sustained turns above correct
split turns. Retaining the high scores leaves two accepted false
endings. Reversing the low scores damages four valid prefixes in isolated
replay. This is a preliminary x86_64 stream diagnostic. No actual
receiver decision changed. Recording decode was disabled in both tools.

## Comparison

For each native 4/0 vote take the real projected residuals of
[696](signed696-results.md) at probe positions 0, 1 and 2, averaged
over frames 40–285. The first rise minus the second, 2b − a − c,
measures how abruptly the first sample recovers. On 84 saved streams
from 680–682 and 696, 58 had that vote. The 34 wrong streams peaked
at 0.49106045. The 24 exact streams started at 0.50177432.
Freeze the midpoint 0.4964173831850071 before generating new inputs.
Above it predicts a sign split where the native choice is kept.

[Held-out test](shape697.py) applied 696's short dip (minimum gain
0.08, half-width 24 samples) to every arm starting at frame 36, with
minima 5 samples before or after each half-frame boundary. Two seeds
6970101–102 contributed eight arms each. Native and instrumented
stream results matched on every input.

| Arm | Dip center | Native stream | Score range | Consequence of the rule |
|---|---|---|---|---|
| Sustained | −5 | 2 wrong | 0.6325–0.6363 | Keep 2 wrong |
| Sustained | +5 | 2 wrong | 0.0820–0.1013 | Reverse 2 |
| Data or probe split | −5 | 4 exact | 0.6616–0.7542 | Keep 4 exact |
| Data or probe split | +5 | 4 exact | 0.4379–0.4845 | Reverse 4 exact |
| Intact | Both | 4 exact | Outside 4/0 | No action |

Every wrong stream passed 100 incorrect bytes with an explicit end.
Every exact stream returned all 300 bytes. Reversing the sign in the
first-block replay changes all 686 tested decisions on each input.
A corrected prefix is insufficient evidence of a full delivery.
Arm counts share noise-free payloads and are not independent trials.

## Timing control

A second exploratory check measured normalized adjacent PCM products
across the 492 known half-frame joins in the same frame range. Exactly
at the generated boundary the sustained scores were +0.9831 to +0.9835
and the splits −0.9835 to −0.9831. Moving the sample pair one sample
earlier or later gave identical ranges across classes, positive in both
directions. This measures the abrupt synthetic inversion with perfect
timing. Reject a single fixed sample as a receiver discriminator.
Next compare a short timing search against intact gain minima and smooth
phase transitions on band-limited inputs before considering sign action.

## Reproduce

Use the stock, tools and retained directories from
[696](signed696-results.md#reproduce). Keep all inputs and logs outside Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/shape697.py" "$d/r652/stock" "$d/state" "$d/shape" "$d/split" "$d/noisy" "$d/edge" "$d/notch" "$d/signed" "$d/angle" > "$d/log697"
python3 -B "$p/check697.py" "$d/shape" "$d/log697"
```

The [scalar check](check697.py) verifies the 16 identities, bytes,
sequence and passing blocks. Expect 2 of 4 wrong and 4 of 8 correct
4/0 cases kept. Logs give seed, arm, offset, native and opposite prefix
errors, stream acceptance, sequence end, bytes, exact, score and keep
prediction. Only 4/0 predictions are in scope.
