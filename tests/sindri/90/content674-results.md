# 674 · The 110A content check verifies a prefix without establishing completeness

December 28 · I16 · Sindri · Preliminary · [Driver](content674.py) · [Checks](check674.py)

**Reject using a positive content verdict as proof of completion.** On
four new fixed-gain 1200S cuts, the checker verified every delivered
byte even when half of the original 720 bytes were missing. All ten
single-bit mismatch controls lost verification. The content test correctly
describes the supplied bytes. The receiver still needs independent evidence
to know whether more bytes were sent.

| Input | Distinct audio checks | Bytes verified per input | Content ok | Checked tail |
|---|---:|---:|---:|---:|
| Intact short | 2 | 360 | 2 | 2 |
| Intact long | 2 | 720 | 2 | 2 |
| Legal unmarked | 2 | 360 | 2 | 0 |
| Cut, scored against both lengths | 4 | 360 | 4 | 0 |

The four cuts are two related stops per seed. Each cut was PCM-identical
for the two original lengths. Both native paths returned exactly the short
payload, losing 360 bytes versus the intact long and none versus the short.
No overlapping errors, extra bytes, fallback or explicit marker on these
cuts. Stream LAST was set. The separate content check was run once per
distinct PCM on the stream output. Do not double-count paired truths or
paths. Withholding every pass without checked tail evidence would exclude
all four long prefixes, the same four full-content short cuts and **two
intact legal unmarked messages**. This fails the valid control requirement.

## Scope and limits

Seeds 6740101 and 6740102 use the [662](prefix662-results.md) temporary
fixed-gain transmitter, padded captures and stops 168000 and 167200.
Follow the [live checker](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L772-L789)
for 48 to 8 kHz resampling, mode and no known start. Use the entire padded
capture in place of a live ring slice. The [feed precedes checking](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L1127-L1152).
The [content verdict](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/content_check.py#L462-L480)
requires verified bytes equal to the submitted payload size. Flip bit zero
of its first byte and rescore the same audio report to check matching.
All ten changed payloads returned “not checked”. Four independent edits
to the saved verdict, verified count, mismatch control or tail field were
also rejected by the study checker.

No claim about application delivery, live timing, historical rates, Pi
agreement or I15 false EOM. No change to the checker or receiver. No
candidate. Next trace actual check-window bounds against full captures
for distinct legal unmarked and clipped cases. Preserve both uncertainty
and bytes when extent is unknown. Only independent framing or expected
length could separate identical inputs without extra assumptions.

## Reproduce

Follow [655 setup](hold655-results.md#reproduction) through chmod only.
Use absolute d and job paths. Tested on Linux x86_64 with GCC 14.2,
Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The first setup attempt
lacked the completed receiver binary. The driver now checks prerequisites.

```sh
set -eu
pin=8441166b4dd64f29d19ceba52734959649945981
git fetch origin "$pin"
c="$d/check674"
mkdir "$c"
git archive "$pin" tools/content_check.py third_party/m110-modem | tar -C "$c" -x
(
  cd "$c/third_party/m110-modem"
  cp test/rx/reencode_check.py "$c/"
  g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -D_USE_MATH_DEFINES \
    api/modem_rx.cpp api/modem_tx.cpp m110a_rx/main.cpp -o "$c/m110a_rx"
)
ln -s "$d/local/modem_tx_wav" "$c/modem_tx_wav"
p=tests/sindri/90
OPENBLAS_NUM_THREADS=1 python3 -B "$p/content674.py" . "$job" "$d/local" "$c" > "$d/674"
python3 -B "$p/check674.py" "$d/674"
```

Require exact table counts and zero changed-byte passes.
