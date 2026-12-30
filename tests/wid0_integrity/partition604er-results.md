# 604er · Local noise changes isolate both damaged words

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**On synthetic 4803416, reducing added noise in the two damaged
windows alone restores all 360 payload bits.** Changing only the
rest leaves 46 stock errors. Each single-window intervention
restores its own word and leaves the other word wrong. This
changes the input. It gives no evidence of a better decoder.

[Plan](outside604eq-results.md#next-check-604er) ·
[intervention](partition604er.py) · [tests](test_partition604er.py)

| Noise reduced in | Stock errors 2 / 6 | Flat errors 2 / 6 |
|---|---:|---:|
| None | 22 / 26 | 17 / 22 |
| 2 | 0 / 26 | 0 / 22 |
| 6 | 22 / 0 | 17 / 0 |
| 2 and 6 | 0 / 0 | 0 / 0 |
| Rest | 20 / 26 | 20 / 22 |
| Rest and 2 | 0 / 26 | 0 / 22 |
| Rest and 6 | 20 / 0 | 20 / 0 |
| All | 0 / 0 | 0 / 0 |

All eight stock inputs acquired and identified with EOM 360 and
ten decoded blocks including the marker. All other seven payload
words remain exact. The flat phase comparison is local only.

Use the archived ARM draw order on local x86_64 at −5 dB. Keep
the same payload, dual paths, clock error, offset and noise samples.
Use the +8 dB noise scale only inside the selected regions. Define
the nominal windows by rounding payload start 8832 plus the block
index times 5120, adjusted for +20 ppm. Each region spans 5,120 of
61,953 samples. The rest covers 51,713. Verify each mixed sample
before filtering against the matching uniform buffer. Check both
uniform filtered waveforms byte for byte and both decoded records
against the original generator. Stock at −5 dB matches the archive.

Filtering can spread effects across boundaries. The rest changes
the block 2 error count, so the words are not fully independent.
These are paired interventions on one signal, with no population
estimate, ARM result or production change.

## Reproduce

Use X from [603](lineage603-results.md#reproduction), the verified
extracted archive. Use the [604cw environment](regenerate604cw-results.md#reproduce)
and a scratch B outside Git. Reuse the 604de baseline if available.
Require exact counts and successful sample and record checks.
Two targeted tests passed.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
test -x "$B/baseline" || python3 -B "$P/kit604ab.py" "$B/baseline"
python3 -B "$P/partition604er.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_partition604er)
~~~

## Next check 604es

Sindri, P0 I01 / R03. From each source draw order take one other
archived WWW case damaged at block 6 and one EEE control. Require
−5 dB, 0.5 ms, at least 280 payload bits, correct end and no stock
recovery. Exclude pilot and prior 604eb/604ec signals. Prefer +6 dB
path imbalance, then order by SHA-256 of 604es- followed by seed.
Freeze before replay. Compare original, block 6 alone, its complement
and uniform +8 dB. Require local repair of each damaged word with
no newly wrong bits anywhere, preserved exact controls and no repair
from the complement for a simple local explanation. Track other
damage separately. No use of 32126442.
