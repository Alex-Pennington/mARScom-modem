# 660 · Why the 300L file and stream disagree

December 28, 2026 · Sindri · P0 I16 · [Scope and controls](extent659-results.md) · [Observer](weight660.py) · [Check](check660.py)

**Preliminary local finding.** On clean/300L/1 a single damaged marker
bit changes what the receiver judges. The file path measures probe SNR
over 636 frames and sees the real marker. It rejects 240 bytes with 21
payload bit errors. The stream measures through 576 frames at the second
block. With this weight the marker has one error and the full payload
has 26. Without a marker the stream retains only the correct first 180
bytes and passes them at finish. This accounts for the path split on
that cut. It does not explain away the noisy prefix accepted on both
paths. **Reject weight selection alone as a remedy.**

All four 48 kHz captures had the same absolute preamble/data start
(24120/254520), phase offset zero and byte-identical file/stream
equalized symbols over the first 576 frames. Native streaming soft
inputs matched both progressive replays byte for byte. Replaying
the native file and stream schedules reproduced each path's first
244 decoded bytes including the marker field before trimming.
Stock and instrumented final outputs matched on both paths.

Each error pair counts **payload bits / marker bits** against the
240-byte truth and the following 32-bit sequence. These are observations
of the copied decoder before any quality decision. Neither an extra
delivery nor a second trial is counted.

| Seed | SNR in dB at 288, 576, 636 frames | 636 weight | 576 weight | Progressive | 288 weight |
|---|---|---|---|---|---|
| 7000051 | 19.50, 5.81, 4.62 | 21 / 0 | 26 / 1 | 26 / 1 | 158 / 11 |
| 7000055 | 18.87, 5.78, 4.61 | 18 / 2 | 18 / 2 | 18 / 2 | 199 / 19 |
| 6590101 | 19.51, 6.01, 4.80 | 1 / 0 | 6 / 0 | 6 / 0 | 159 / 19 |
| 6590102 | 18.90, 5.98, 4.79 | 4 / 0 | 11 / 0 | 11 / 0 | 161 / 14 |

The table applies to both 576 and 636 file frames at the indicated
weight windows. Progressive uses cumulative probes through each block.
All first 180 bytes were correct. Removing the last 60 frames **from
decoding** while keeping the fixed estimate left every listed error
count and first marker position unchanged. Changing only the fixed
estimate on the same 576 frames flipped the clean survey
marker. Using only the initial high SNR missed every marker. The
636-frame estimate is retrospective and unavailable at early release.
No estimate produced a correct full payload on any cut. Matching counts
in counterfactuals do not imply identical errors.

No new seeds or claim about population rates. These are the four cuts
from 659, including its two disjoint controls, on x86_64. No authenticated
Pi inputs. [Native file weighting](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L492-L502)
and [stream weighting](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L2716-L2734)
remain unchanged. No candidate.

## Reproduction

Use [659 prerequisites and job checkout](extent659-results.md#reproduce)
through setting job and d. From the research root run

```sh
python3 -B tests/sindri/90/weight660.py . "$job" > "$d/660"
python3 -B tests/sindri/90/check660.py "$d/660"
```

The driver uses temporary source and task copies for just the late cut.
Require exact integer matches, the SNR intervals in the checker and
native parity. Passing reproduces the failure. Next check whether the
final packet can be bound to explicit, inferred or absent marker
evidence without conflating quality or earlier block release.
