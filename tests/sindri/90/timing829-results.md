# 829 · Existing stream gain clears the three selected timing failures

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0a563c812694a8aeb4db50a9134f9a9e1c39f0a2/SINDRI_STATUS.md)

**Preliminary local timing check.** Accepted exact streaming delivery
rose from 16/20 to 20/20. Three wrong accepts corrected and one exact
rejection recovered. Zero exact losses, new wrong bits, wrong passing
trial records, fallback or missing sequence markers. Four payloads
selected with prior results known. These are dependent contrasts,
outside the fresh [ARM64 comparison](arm808-results.md). No new
candidate or repeat submission.

| Group | Stock stream exact | Trial stream exact | Stock wrong accepts | Unchanged file exact |
|---|---:|---:|---:|---:|
| Early noise | 3/4 | 4/4 | 0 | 3/4 |
| Center noise | 1/3 | 3/3 | 2 | 1/3 |
| Late noise | 2/3 | 3/3 | 1 | 2/3 |
| Matched pure | 10/10 | 10/10 | 0 | 10/10 |

Stream errors on 8120104 center and late and 8260102 center fell from
10, 7 and 5 to zero. File outputs remained byte-identical between
arms, including all three wrong accepts and the early rejection.
Stock file and stream payloads differed at 667, 682 and 684 on
centered 8120104 only. The 8260102 five errors were identical.

Early 8120101 had exact stock bytes with block quality 0.499524 dB
[below 0.5](shift812-results.md), rounded to 0.50 by the reporter.
Trial quality printed 0.91 dB. Both emitted 22 records before finish.
The first check incorrectly required stock completion there.
[Source](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/test/rx/stream_vs_whole.cpp)
records completion separately after taking blocks. The corrected check
requires this specific stock noncompletion, all original release flags
and trial completion throughout. Offline replay provides no live latency
or interoperability evidence.

## Reproduction

Retain [824](probe824-results.md#reproduction), [826](hold826-results.md#reproduction)
and [812](shift812-results.md#reproduction) outputs. Use [807](stream807.py)
unchanged on the [timing roster](timing829.py).

```sh
python3 -B "$p/timing829.py" . "$job" > "$d/829"
python3 -B "$p/check829.py" "$d/829" "$d/824" "$d/826" "$d/812"
```

[Check](check829.py) requires identical PCM, retained stock outcomes
and block flags, paired source, file results and marker protection.
Match counts exactly. Next challenge amplitude dependence with clipped
and rescaled versions of the same fresh mixture plus clean controls.
