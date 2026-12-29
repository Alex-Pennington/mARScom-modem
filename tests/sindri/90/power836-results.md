# 836 · A twofold power rise misses all six full-level losses

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/32923472f8e3a27f7dac5f11385e1bf7fd687d54/SINDRI_STATUS.md)

**Reject the high-power warning. Keep unrestricted gain off.** In
[835](half835-results.md) the submitted stream trial lost six full
clips against stock and recovered five scaled exacts. A twofold rise
in pre-DFE power identified none of the full clips within two frames
or anywhere in the 36-frame window. It fired instead at the last
frame of every scaled clip. No change to the receiver or the [Pi
comparison](arm808-results.md). The latter omits full clips.

| Input | First-frame ratio range | Peak ratio range | Hit by second frame | Hit anywhere in block |
|---|---:|---:|---:|---:|
| Intact | 0.9990–1.0002 | 1.0006–1.0014 | 0/6 | 0/6 |
| Full clip | 1.3773–1.5043 | 1.7255–1.9038 | 0/6 | 0/6 |
| Scaled | 0.0355–0.0388 | 2.7171–3.0047 | 0/6 | 6/6 |

The [observer](power836.sh) measures mean squared magnitude of the
phase-corrected input before the gain multiplier. The [check](power836.py)
uses the first available observation per 40-symbol frame divided by the
mean of the preceding 36 frames. Frame indices 252–287 are the scored
region. This diagnoses six reused synthetic payloads. It does not show
that a reliable trigger exists elsewhere, or that switching the gain
would preserve bytes, early records or quality.

## Reproduction

Use the [831 temporary build](verify831-results.md#independent-reconstruction).

```sh
bash "$p/power836.sh" "$d/build831"
python3 -B "$p/power836.py" "$d/build831"
```

Require identical instrumented and original trial payloads, status,
gates and block flags on all 18 inputs. Match ratios within 0.0001,
every scaled hit at offset 35 and no other hits. Next test sustained
low power on disjoint shifted controls before considering a change.
