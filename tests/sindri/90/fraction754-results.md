# 754 · Independent fractional receive timing exposes missing candidates

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a271f6eaa89e33364b263166eeea727b8432b364/SINDRI_BACKLOG.md)

**Reject.** [753](flank753-results.md) gave six exact clean fade
winners in each arm. All six came from the two seeds without pre-fade
noise. The seventh exact winner was nonclean and ineligible. The
zero-delay early recovery on 7540102 became a miss at +0.45 while its
late miss became exact. Both retained nonclean status.

| Condition | Inputs | Stock exact | Truth listed | Contested | Exact winners | Clean exact | Ties | Wrong with clean match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero delay fades | 12 | 0 | 9 | 8 | 7 | 6 | 0 | 0 |
| Fractional fades | 12 | 0 | 8 | 8 | 7 | 6 | 1 | 0 |
| Zero delay controls | 8 | 4 | 4 | 0 | 4 | 4 | 0 | 0 |
| Fractional controls | 8 | 4 | 4 | 0 | 4 | 4 | 0 | 0 |

All 24 fades triggered. All 16 intact full and low controls passed
through unchanged. On the two noisy seeds all eight intact observations
were already nonclean wrong. Do not assign those underlying errors to
the fade. No exact stock losses or new clean wrong winners. Stock had
six clean wrong fades per arm. File and stream matched. These are
repeated conditions on four seeds, with no general rate inference.

7540104 lacked truth on all six fades. 7540102 lacked it on fractional
early. Its unshifted center and late ranked wrong despite truth being
present. Its fractional center tied. Test how much of the distinguishing
waveform lies inside the scored window before altering the ranking.

## Reproduction

Follow [753 prerequisites](flank753-results.md#reproduction).
Use a new private scratch path for the optional synthetic cache.

```sh
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/fraction754.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/cache754" > "$d/fraction754"
python3 -B "$p" check "$d/fraction754"
```

The [driver](fraction754.py) pairs zero delay with +0.45 samples
on 7540101–102 and −0.45 on 103–104, using a normalized 65-tap
Kaiser-windowed sinc at 48 kHz, beta 8.6. Scale to 0.8 before
[737 noise](noise737-results.md). Even seeds receive 900 counts RMS
before fading. Pair post-fade RMS 4 across conditions. Require 40
unique records and the table above. Totals use [751 fields](flags751-results.md).
Keep all logs, waveforms and candidate arrays outside Git.
