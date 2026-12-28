# 675 · A 150S block passes wrong even without the phase reversal

December 28 · P0 I22 · Sindri · Preliminary stock diagnostic · [Driver](track675.py) · [Checks](check675.py)

Both native paths accepted 240 bytes with a true marker and wrong payload
on **three of three** locally attenuated, clipped-noise inputs without a
phase step. At the original clipped level all three were exact. That is
three paired exact losses to wrong deliveries per path and zero gains
under this input change. No decoder was changed. Two seeds were fresh.
These severe synthetic cases provide no estimate of prevalence.

| Seed | File / stream wrong bits without step, scaled clip | Block 7 passing margin, dB | Early wrong bits with step, scaled clip / unsaturated / RMS twin |
|---|---:|---:|---:|
| 6700101 | 3 / 3 | +0.125 | 13 / 7 / 0 |
| 6750101 | 17 / 16 | +0.074 | 30 / 3 / 0 |
| 6750102 | 18 / 19 | +0.041 | 27 / 2 / 0 |

All 15 other no-step arms were exact and accepted per path. Of 18
stepped arms, only the three original clipped arms were accepted, all
exact. The other 15 were corrupt and rejected per path. Six of those
already released a wrong passing block. All nine early wrong passes
including the unstepped trio were in block 7. No extensions or inverted
message claim. This separates I22 from I15 false markers and I16
missing markers.

## What changed

At 48 kHz alter only samples [254400,283200), before the optional
sign reversal at 283286. For each seed use intact, clipped (Gaussian
sigma 32000 added then clamped), that clip scaled by 0.16, the same
mixture scaled by 0.16 before rounding without saturation, clean times
0.16, and clean scaled to match unsaturated RMS within 0.1 count.
The clipped arms saturated 9084, 9132 and 9043 of 28800 draws respectively.
There are 36 distinct WAVs. The four overlapping [670](boundary670-results.md)
inputs now have tracker observations and matched saved PCM hashes,
decisions and common release fields.

The stream uses the [tracking DFE](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/equalizer/frame_dfe.h#L168-L203).
Record its 11 forward and five feedback complex coefficients after
selected frames. All 18 step/no-step pairs agreed through sampled frame
287 and first differed at sampled frame 288. The center tap magnitude
at 287 ranged from 0.884 to 0.912 for original clipping and 2.248 to
2.283 for scaled clipping. Clean gain-only exceeded 3.31 without a
single wrong block 7. Reject center magnitude alone as a monotone veto.
Unsaturated noise with the step caused early errors on every seed while
the clean RMS twins had none. Neither clipping nor power alone explains
the spill. The DFE trace is observational. At block 7 release, 776 bits
were decided, **56 beyond** its nominal end. Block 8 rejection comes later.

## Reproduce

Use [655 setup](hold655-results.md#reproduction) through assigning job
and d, with Git, Bash, GNU tar, GCC 14.2 and Python 3.12.16 on Linux
x86_64. Fetch the [source](https://github.com/Alex-Pennington/mARScom-modem/commit/8441166b4dd64f29d19ceba52734959649945981).
Only the temporary observer sees the tap hook. Require byte and
non-timing stdout parity against stock on identical audio and the
pinned verifier on the selected arms. Keep raw files outside Git.

```sh
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
p=tests/sindri/90
python3 -B "$p/track675.py" . "$job" > "$d/675"
python3 -B "$p/check675.py" "$d/675"
```

Append the saved 670 path to the checker if available. Require exact
counts and rounded margins within 0.001 dB. No live, ARM or #90 receipt
claim. Next [676](level676-plan.md) separates rounding from level and
saturation. No candidate.
