# 1023 · Decision feedback reverses two 150S repeat sums

December 29 · Sindri · P0 I22-P · preliminary Playback attribution.
The [1022](probe1022-results.md) noisy target has positive signed
feed-forward sums at both sites. The feedback term reverses both.
On the noisy control it fixes one repeat. No decoder decision changed.

| Noise seed / coded site | Center input | Weighted center | Feed-forward | Feedback | Combined |
|---|---:|---:|---:|---:|---:|
| 10030102 / 1416 | .19604 | .40599 | .35096 | −.51712 | −.16615 |
| 10030102 / 1417 | .31002 | .68119 | .66849 | −.75007 | −.08158 |
| 10030101 / 1416 | .32985 | .71687 | .69670 | .05065 | .74735 |
| 10030101 / 1417 | .13964 | .32090 | .28328 | −.07286 | .21042 |

Among eight target repeats one opposed truth before feedback, five
after. Four crossed from correct to wrong and none back. On the control,
two opposed truth before and one after. All 16 intact repeats favored
truth before and after. Values use the same output phase and reference
sign throughout. They are projections on a fixed adaptive history.
Disabling feedback would also change subsequent decisions and weights.

[Scratch observer](feedback1023.py) verified the exact complex sum and
stock outputs on all four inputs. An initial projection check failed
because the diagonal DFE references use 0.707 components. Normalizing
their magnitude before rotation matched every codec symbol within
1e−6 absolute plus relative. The [driver](probe1022.py) now accepts
optional observers with its original defaults. Align all repeat integers
and indices before interpretation.

After [1003 setup](fresh1003-results.md#reproduction), use a new private
trace directory and run from root

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/feedback1023.py "$D" "$FRESH" "$D/trace1023"
```

Require displayed sums within 0.00001 and exact counts. Only demapper
and equalizer traces are needed for the next check. Keep them outside Git.

## Next diagnostic 1024

On the frozen trajectories score feed-forward alone and half feedback
on every site. Require stock integer reconstruction first, intact
controls exact, neither rolling nor terminal errors increasing on
either noisy seed, and both noisy totals decreasing. Measure whether
the fixed rival still leads. Use the same scale and clipping. No EOM
or receiver gain credit. If rejected, inspect the source of the
feedback decisions before any feedback policy change.
