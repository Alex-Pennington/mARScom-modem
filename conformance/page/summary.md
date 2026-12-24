# Modem conformance

Modem commit `6f356975890c8c88e1f98a892c98695283dd6328`

91 runnable lines, 25 gaps

- Line results, file and stream: 182 pass, 0 fail, 0 incomplete, 0 invalid
- Unbroken full-length runs: 2 pass, 0 fail, 0 incomplete, 0 invalid
- Refused inputs: 0 (0 counted against a line, 0 belonging to no line)

## How to read this page

**A line with a number of segments is a sum of independent transmissions, not one unbroken transmission.** Each segment has its own data and channel seed. Their bits and errors are summed, and the line passes if the total errors are within the limit for the total bits. MIL-STD-188-110D C.6.1 fixes the time measured per condition: "Each condition shall be measured for at least 60 minutes" (AWGN), "at least 5 hours" (Poor). A line marked whole is one transmission.

Errors are shown as errors / allowed errors. Sync lines use acquisition, EOM and exact length instead of an error limit. INCOMPLETE means a segment is missing. INVALID means a record was refused. Neither is a pass, and no error total is given. A flagged segment did not acquire or lost its EOM.

Each verdict links to its records in [segments.md](segments.md). The verdicts come from [combine.py](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/main/workloads/mars-suite/modem-110-full-x86/combine.py).

## Unbroken full-length runs

Each is one transmission of the full length. It is separate from the line's result below and is never summed into it.

| Line | Path | Result | Errors / allowed | Bits | Acquired | EOM |
|---|---|---|---|---:|---|---|
| 110D-D-wid0L-awgn | file | [pass](segments.md#110d-d-wid0l-awgn-file-unbroken) | 0 / 2 | 270000 | yes | yes |
| 110B-C-3200VL-poor | file | [pass](segments.md#110b-c-3200vl-poor-file-unbroken) | 5 / 576 | 57600000 | yes | yes |

## Lines

| Line | File | Errors / allowed | Segments | Stream | Errors / allowed | Segments |
|---|---|---|---|---|---|---|
| 110A-4800Z-1fixed | [pass](segments.md#110a-4800z-1fixed-file) | 394 / 17280 | 9 | [pass](segments.md#110a-4800z-1fixed-stream) | 195 / 17280 | 9 |
| 110A-4800Z-2f-2ms-0p5hz | [pass](segments.md#110a-4800z-2f-2ms-0p5hz-file) | 5889 / 17280 | 9 | [pass](segments.md#110a-4800z-2f-2ms-0p5hz-stream) | 2448 / 17280 | 9 |
| 110A-2400L-1fixed | [pass](segments.md#110a-2400l-1fixed-file) | 0 / 86 | 9 | [pass](segments.md#110a-2400l-1fixed-stream) | 0 / 86 | 9 |
| 110A-2400L-2f-2ms-1hz | [pass](segments.md#110a-2400l-2f-2ms-1hz-file) | 58 / 86 | 9 | [pass](segments.md#110a-2400l-2f-2ms-1hz-stream) | 0 / 86 | 9 |
| 110A-2400L-2f-2ms-5hz | [pass](segments.md#110a-2400l-2f-2ms-5hz-file) | 3207 / 8640 | 9 | [pass](segments.md#110a-2400l-2f-2ms-5hz-stream) | 20 / 8640 | 9 |
| 110A-2400L-2f-5ms-1hz | [pass](segments.md#110a-2400l-2f-5ms-1hz-file) | 0 / 86 | 9 | [pass](segments.md#110a-2400l-2f-5ms-1hz-stream) | 0 / 86 | 9 |
| 110A-1200L-2f-2ms-1hz | [pass](segments.md#110a-1200l-2f-2ms-1hz-file) | 0 / 43 | 9 | [pass](segments.md#110a-1200l-2f-2ms-1hz-stream) | 0 / 43 | 9 |
| 110A-600L-2f-2ms-1hz | [pass](segments.md#110a-600l-2f-2ms-1hz-file) | 0 / 21 | 9 | [pass](segments.md#110a-600l-2f-2ms-1hz-stream) | 0 / 21 | 9 |
| 110A-300L-2f-5ms-5hz | [pass](segments.md#110a-300l-2f-5ms-5hz-file) | 0 / 10 | 9 | [pass](segments.md#110a-300l-2f-5ms-5hz-stream) | 0 / 10 | 9 |
| 110A-150L-2f-5ms-5hz | [pass](segments.md#110a-150l-2f-5ms-5hz-file) | 0 / 5 | 9 | [pass](segments.md#110a-150l-2f-5ms-5hz-stream) | 0 / 5 | 9 |
| 110A-75L-2f-5ms-5hz | [pass](segments.md#110a-75l-2f-5ms-5hz-file) | 0 / 2 | 9 | [pass](segments.md#110a-75l-2f-5ms-5hz-stream) | 0 / 2 | 9 |
| 110B-4800Z-1fixed | [pass](segments.md#110b-4800z-1fixed-file) | 422 / 17280 | 9 | [pass](segments.md#110b-4800z-1fixed-stream) | 184 / 17280 | 9 |
| 110B-4800Z-2f-2ms-0p5hz | [pass](segments.md#110b-4800z-2f-2ms-0p5hz-file) | 6366 / 17280 | 9 | [pass](segments.md#110b-4800z-2f-2ms-0p5hz-stream) | 2476 / 17280 | 9 |
| 110B-2400L-1fixed | [pass](segments.md#110b-2400l-1fixed-file) | 0 / 86 | 9 | [pass](segments.md#110b-2400l-1fixed-stream) | 0 / 86 | 9 |
| 110B-2400L-2f-2ms-1hz | [pass](segments.md#110b-2400l-2f-2ms-1hz-file) | 16 / 86 | 9 | [pass](segments.md#110b-2400l-2f-2ms-1hz-stream) | 0 / 86 | 9 |
| 110B-2400L-2f-2ms-5hz | [pass](segments.md#110b-2400l-2f-2ms-5hz-file) | 3174 / 8640 | 9 | [pass](segments.md#110b-2400l-2f-2ms-5hz-stream) | 15 / 8640 | 9 |
| 110B-2400L-2f-5ms-1hz | [pass](segments.md#110b-2400l-2f-5ms-1hz-file) | 0 / 86 | 9 | [pass](segments.md#110b-2400l-2f-5ms-1hz-stream) | 0 / 86 | 9 |
| 110B-1200L-2f-2ms-1hz | [pass](segments.md#110b-1200l-2f-2ms-1hz-file) | 0 / 43 | 9 | [pass](segments.md#110b-1200l-2f-2ms-1hz-stream) | 0 / 43 | 9 |
| 110B-600L-2f-2ms-1hz | [pass](segments.md#110b-600l-2f-2ms-1hz-file) | 0 / 21 | 9 | [pass](segments.md#110b-600l-2f-2ms-1hz-stream) | 0 / 21 | 9 |
| 110B-300L-2f-5ms-5hz | [pass](segments.md#110b-300l-2f-5ms-5hz-file) | 0 / 10 | 9 | [pass](segments.md#110b-300l-2f-5ms-5hz-stream) | 0 / 10 | 9 |
| 110B-150L-2f-5ms-5hz | [pass](segments.md#110b-150l-2f-5ms-5hz-file) | 0 / 5 | 9 | [pass](segments.md#110b-150l-2f-5ms-5hz-stream) | 0 / 5 | 9 |
| 110B-75L-2f-5ms-5hz | [pass](segments.md#110b-75l-2f-5ms-5hz-file) | 0 / 2 | 9 | [pass](segments.md#110b-75l-2f-5ms-5hz-stream) | 0 / 2 | 9 |
| 110B-C-9600VL-awgn | [pass](segments.md#110b-c-9600vl-awgn-file) | 0 / 345 | 3 | [pass](segments.md#110b-c-9600vl-awgn-stream) | 0 / 345 | 3 |
| 110B-C-9600VL-poor | [pass](segments.md#110b-c-9600vl-poor-file) | 0 / 1728 | 15 | [pass](segments.md#110b-c-9600vl-poor-stream) | 0 / 1728 | 15 |
| 110B-C-8000VL-awgn | [pass](segments.md#110b-c-8000vl-awgn-file) | 0 / 288 | 3 | [pass](segments.md#110b-c-8000vl-awgn-stream) | 0 / 288 | 3 |
| 110B-C-8000VL-poor | [pass](segments.md#110b-c-8000vl-poor-file) | 0 / 1440 | 15 | [pass](segments.md#110b-c-8000vl-poor-stream) | 0 / 1440 | 15 |
| 110B-C-6400VL-awgn | [pass](segments.md#110b-c-6400vl-awgn-file) | 0 / 230 | 3 | [pass](segments.md#110b-c-6400vl-awgn-stream) | 0 / 230 | 3 |
| 110B-C-6400VL-poor | [pass](segments.md#110b-c-6400vl-poor-file) | 27 / 1152 | 15 | [pass](segments.md#110b-c-6400vl-poor-stream) | 22 / 1152 | 15 |
| 110B-C-4800VL-awgn | [pass](segments.md#110b-c-4800vl-awgn-file) | 0 / 172 | 3 | [pass](segments.md#110b-c-4800vl-awgn-stream) | 0 / 172 | 3 |
| 110B-C-4800VL-poor | [pass](segments.md#110b-c-4800vl-poor-file) | 19 / 864 | 15 | [pass](segments.md#110b-c-4800vl-poor-stream) | 15 / 864 | 15 |
| 110B-C-3200VL-awgn | [pass](segments.md#110b-c-3200vl-awgn-file) | 0 / 115 | 3 | [pass](segments.md#110b-c-3200vl-awgn-stream) | 0 / 115 | 3 |
| 110B-C-3200VL-poor | [pass](segments.md#110b-c-3200vl-poor-file) | 27 / 576 | 15 | [pass](segments.md#110b-c-3200vl-poor-stream) | 14 / 576 | 15 |
| 110B-C-9600VL-doppler-shift-p75 | [pass](segments.md#110b-c-9600vl-doppler-shift-p75-file) | 0 / sync | whole | [pass](segments.md#110b-c-9600vl-doppler-shift-p75-stream) | 0 / sync | whole |
| 110B-C-9600VL-doppler-shift-m75 | [pass](segments.md#110b-c-9600vl-doppler-shift-m75-file) | 0 / sync | whole | [pass](segments.md#110b-c-9600vl-doppler-shift-m75-stream) | 0 / sync | whole |
| 110B-C-9600VL-doppler-sweep | [pass](segments.md#110b-c-9600vl-doppler-sweep-file) | 0 / 345 | 3 | [pass](segments.md#110b-c-9600vl-doppler-sweep-stream) | 0 / 345 | 3 |
| 110D-4800Z-1fixed | [pass](segments.md#110d-4800z-1fixed-file) | 394 / 17280 | 9 | [pass](segments.md#110d-4800z-1fixed-stream) | 195 / 17280 | 9 |
| 110D-4800Z-2f-2ms-0p5hz | [pass](segments.md#110d-4800z-2f-2ms-0p5hz-file) | 5889 / 17280 | 9 | [pass](segments.md#110d-4800z-2f-2ms-0p5hz-stream) | 2448 / 17280 | 9 |
| 110D-2400L-1fixed | [pass](segments.md#110d-2400l-1fixed-file) | 0 / 86 | 9 | [pass](segments.md#110d-2400l-1fixed-stream) | 0 / 86 | 9 |
| 110D-2400L-2f-2ms-1hz | [pass](segments.md#110d-2400l-2f-2ms-1hz-file) | 58 / 86 | 9 | [pass](segments.md#110d-2400l-2f-2ms-1hz-stream) | 0 / 86 | 9 |
| 110D-2400L-2f-2ms-5hz | [pass](segments.md#110d-2400l-2f-2ms-5hz-file) | 3207 / 8640 | 9 | [pass](segments.md#110d-2400l-2f-2ms-5hz-stream) | 20 / 8640 | 9 |
| 110D-2400L-2f-5ms-1hz | [pass](segments.md#110d-2400l-2f-5ms-1hz-file) | 0 / 86 | 9 | [pass](segments.md#110d-2400l-2f-5ms-1hz-stream) | 0 / 86 | 9 |
| 110D-1200L-2f-2ms-1hz | [pass](segments.md#110d-1200l-2f-2ms-1hz-file) | 0 / 43 | 9 | [pass](segments.md#110d-1200l-2f-2ms-1hz-stream) | 0 / 43 | 9 |
| 110D-600L-2f-2ms-1hz | [pass](segments.md#110d-600l-2f-2ms-1hz-file) | 0 / 21 | 9 | [pass](segments.md#110d-600l-2f-2ms-1hz-stream) | 0 / 21 | 9 |
| 110D-300L-2f-5ms-5hz | [pass](segments.md#110d-300l-2f-5ms-5hz-file) | 0 / 10 | 9 | [pass](segments.md#110d-300l-2f-5ms-5hz-stream) | 0 / 10 | 9 |
| 110D-150L-2f-5ms-5hz | [pass](segments.md#110d-150l-2f-5ms-5hz-file) | 0 / 5 | 9 | [pass](segments.md#110d-150l-2f-5ms-5hz-stream) | 0 / 5 | 9 |
| 110D-75L-2f-5ms-5hz | [pass](segments.md#110d-75l-2f-5ms-5hz-file) | 0 / 2 | 9 | [pass](segments.md#110d-75l-2f-5ms-5hz-stream) | 0 / 2 | 9 |
| 110D-C-9600VL-awgn | [pass](segments.md#110d-c-9600vl-awgn-file) | 0 / 345 | 3 | [pass](segments.md#110d-c-9600vl-awgn-stream) | 0 / 345 | 3 |
| 110D-C-9600VL-poor | [pass](segments.md#110d-c-9600vl-poor-file) | 0 / 1728 | 15 | [pass](segments.md#110d-c-9600vl-poor-stream) | 0 / 1728 | 15 |
| 110D-C-8000VL-awgn | [pass](segments.md#110d-c-8000vl-awgn-file) | 0 / 288 | 3 | [pass](segments.md#110d-c-8000vl-awgn-stream) | 0 / 288 | 3 |
| 110D-C-8000VL-poor | [pass](segments.md#110d-c-8000vl-poor-file) | 0 / 1440 | 15 | [pass](segments.md#110d-c-8000vl-poor-stream) | 0 / 1440 | 15 |
| 110D-C-6400VL-awgn | [pass](segments.md#110d-c-6400vl-awgn-file) | 0 / 230 | 3 | [pass](segments.md#110d-c-6400vl-awgn-stream) | 0 / 230 | 3 |
| 110D-C-6400VL-poor | [pass](segments.md#110d-c-6400vl-poor-file) | 40 / 1152 | 15 | [pass](segments.md#110d-c-6400vl-poor-stream) | 0 / 1152 | 15 |
| 110D-C-4800VL-awgn | [pass](segments.md#110d-c-4800vl-awgn-file) | 0 / 172 | 3 | [pass](segments.md#110d-c-4800vl-awgn-stream) | 0 / 172 | 3 |
| 110D-C-4800VL-poor | [pass](segments.md#110d-c-4800vl-poor-file) | 21 / 864 | 15 | [pass](segments.md#110d-c-4800vl-poor-stream) | 8 / 864 | 15 |
| 110D-C-3200VL-awgn | [pass](segments.md#110d-c-3200vl-awgn-file) | 0 / 115 | 3 | [pass](segments.md#110d-c-3200vl-awgn-stream) | 0 / 115 | 3 |
| 110D-C-3200VL-poor | [pass](segments.md#110d-c-3200vl-poor-file) | 12 / 576 | 15 | [pass](segments.md#110d-c-3200vl-poor-stream) | 0 / 576 | 15 |
| 110D-C-9600VL-doppler-shift-p75 | [pass](segments.md#110d-c-9600vl-doppler-shift-p75-file) | 0 / sync | whole | [pass](segments.md#110d-c-9600vl-doppler-shift-p75-stream) | 0 / sync | whole |
| 110D-C-9600VL-doppler-shift-m75 | [pass](segments.md#110d-c-9600vl-doppler-shift-m75-file) | 0 / sync | whole | [pass](segments.md#110d-c-9600vl-doppler-shift-m75-stream) | 0 / sync | whole |
| 110D-C-9600VL-doppler-sweep | [pass](segments.md#110d-c-9600vl-doppler-sweep-file) | 0 / 345 | 3 | [pass](segments.md#110d-c-9600vl-doppler-sweep-stream) | 0 / 345 | 3 |
| 110D-D-wid0L-awgn | [pass](segments.md#110d-d-wid0l-awgn-file) | 0 / 2 | 3 | [pass](segments.md#110d-d-wid0l-awgn-stream) | 0 / 2 | 3 |
| 110D-D-wid0L-poor | [pass](segments.md#110d-d-wid0l-poor-file) | 0 / 13 | 15 | [pass](segments.md#110d-d-wid0l-poor-stream) | 0 / 13 | 15 |
| 110D-D-wid1L-awgn | [pass](segments.md#110d-d-wid1l-awgn-file) | 0 / 5 | 3 | [pass](segments.md#110d-d-wid1l-awgn-stream) | 0 / 5 | 3 |
| 110D-D-wid1L-poor | [pass](segments.md#110d-d-wid1l-poor-file) | 0 / 27 | 15 | [pass](segments.md#110d-d-wid1l-poor-stream) | 0 / 27 | 15 |
| 110D-D-wid2L-awgn | [pass](segments.md#110d-d-wid2l-awgn-file) | 0 / 10 | 3 | [pass](segments.md#110d-d-wid2l-awgn-stream) | 0 / 10 | 3 |
| 110D-D-wid2L-poor | [pass](segments.md#110d-d-wid2l-poor-file) | 0 / 54 | 15 | [pass](segments.md#110d-d-wid2l-poor-stream) | 0 / 54 | 15 |
| 110D-D-wid3L-awgn | [pass](segments.md#110d-d-wid3l-awgn-file) | 0 / 21 | 3 | [pass](segments.md#110d-d-wid3l-awgn-stream) | 0 / 21 | 3 |
| 110D-D-wid3L-poor | [pass](segments.md#110d-d-wid3l-poor-file) | 0 / 108 | 15 | [pass](segments.md#110d-d-wid3l-poor-stream) | 0 / 108 | 15 |
| 110D-D-wid4L-awgn | [pass](segments.md#110d-d-wid4l-awgn-file) | 0 / 43 | 3 | [pass](segments.md#110d-d-wid4l-awgn-stream) | 0 / 43 | 3 |
| 110D-D-wid4L-poor | [pass](segments.md#110d-d-wid4l-poor-file) | 19 / 216 | 15 | [pass](segments.md#110d-d-wid4l-poor-stream) | 11 / 216 | 15 |
| 110D-D-wid5L-awgn | [pass](segments.md#110d-d-wid5l-awgn-file) | 0 / 57 | 3 | [pass](segments.md#110d-d-wid5l-awgn-stream) | 0 / 57 | 3 |
| 110D-D-wid5L-poor | [pass](segments.md#110d-d-wid5l-poor-file) | 4 / 288 | 15 | [pass](segments.md#110d-d-wid5l-poor-stream) | 8 / 288 | 15 |
| 110D-D-wid6L-awgn | [pass](segments.md#110d-d-wid6l-awgn-file) | 0 / 115 | 3 | [pass](segments.md#110d-d-wid6l-awgn-stream) | 0 / 115 | 3 |
| 110D-D-wid6L-poor | [pass](segments.md#110d-d-wid6l-poor-file) | 9 / 576 | 15 | [pass](segments.md#110d-d-wid6l-poor-stream) | 4 / 576 | 15 |
| 110D-D-wid7L-awgn | [pass](segments.md#110d-d-wid7l-awgn-file) | 0 / 172 | 3 | [pass](segments.md#110d-d-wid7l-awgn-stream) | 0 / 172 | 3 |
| 110D-D-wid7L-poor | [pass](segments.md#110d-d-wid7l-poor-file) | 26 / 864 | 15 | [pass](segments.md#110d-d-wid7l-poor-stream) | 30 / 864 | 15 |
| 110D-D-wid8L-awgn | [pass](segments.md#110d-d-wid8l-awgn-file) | 0 / 230 | 3 | [pass](segments.md#110d-d-wid8l-awgn-stream) | 0 / 230 | 3 |
| 110D-D-wid8L-poor | [pass](segments.md#110d-d-wid8l-poor-file) | 61 / 1152 | 15 | [pass](segments.md#110d-d-wid8l-poor-stream) | 80 / 1152 | 15 |
| 110D-D-wid9L-awgn | [pass](segments.md#110d-d-wid9l-awgn-file) | 0 / 288 | 3 | [pass](segments.md#110d-d-wid9l-awgn-stream) | 0 / 288 | 3 |
| 110D-D-wid9L-poor | [pass](segments.md#110d-d-wid9l-poor-file) | 65 / 1440 | 15 | [pass](segments.md#110d-d-wid9l-poor-stream) | 74 / 1440 | 15 |
| 110D-D-wid10L-awgn | [pass](segments.md#110d-d-wid10l-awgn-file) | 0 / 345 | 3 | [pass](segments.md#110d-d-wid10l-awgn-stream) | 0 / 345 | 3 |
| 110D-D-wid10L-poor | [pass](segments.md#110d-d-wid10l-poor-file) | 719 / 1728 | 15 | [pass](segments.md#110d-d-wid10l-poor-stream) | 850 / 1728 | 15 |
| 110D-D-wid11L-awgn | [pass](segments.md#110d-d-wid11l-awgn-file) | 0 / 432 | 3 | [pass](segments.md#110d-d-wid11l-awgn-stream) | 0 / 432 | 3 |
| 110D-D-wid12L-awgn | [pass](segments.md#110d-d-wid12l-awgn-file) | 0 / 576 | 3 | [pass](segments.md#110d-d-wid12l-awgn-stream) | 0 / 576 | 3 |
| 110D-D-wid13L-awgn | [pass](segments.md#110d-d-wid13l-awgn-file) | 0 / 86 | 3 | [pass](segments.md#110d-d-wid13l-awgn-stream) | 0 / 86 | 3 |
| 110D-D-wid13L-poor | [pass](segments.md#110d-d-wid13l-poor-file) | 17 / 432 | 15 | [pass](segments.md#110d-d-wid13l-poor-stream) | 24 / 432 | 15 |
| 110D-D-static-3k-wid2L | [pass](segments.md#110d-d-static-3k-wid2l-file) | 0 / 1 | whole | [pass](segments.md#110d-d-static-3k-wid2l-stream) | 0 / 1 | whole |
| 110D-D-static-3k-wid10L | [pass](segments.md#110d-d-static-3k-wid10l-file) | 0 / 57 | whole | [pass](segments.md#110d-d-static-3k-wid10l-stream) | 0 / 57 | whole |
| 110D-D-static-3k-wid12L | [pass](segments.md#110d-d-static-3k-wid12l-file) | 0 / 96 | whole | [pass](segments.md#110d-d-static-3k-wid12l-stream) | 0 / 96 | whole |
| 110D-D-wid10L-doppler-shift-p75 | [pass](segments.md#110d-d-wid10l-doppler-shift-p75-file) | 20 / sync | whole | [pass](segments.md#110d-d-wid10l-doppler-shift-p75-stream) | 4 / sync | whole |
| 110D-D-wid10L-doppler-shift-m75 | [pass](segments.md#110d-d-wid10l-doppler-shift-m75-file) | 6 / sync | whole | [pass](segments.md#110d-d-wid10l-doppler-shift-m75-stream) | 11 / sync | whole |
| 110D-D-wid10L-doppler-sweep | [pass](segments.md#110d-d-wid10l-doppler-sweep-file) | 0 / 345 | 3 | [pass](segments.md#110d-d-wid10l-doppler-sweep-stream) | 0 / 345 | 3 |

## Gaps

Appendix D results cover 3 kHz only. Wider settings remain open under [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19).

| Line | Issue |
|---|---|
| 110B-C-12800VL-awgn | [#18](https://github.com/Alex-Pennington/mARScom-modem/issues/18) |
| 110D-C-12800VL-awgn | [#18](https://github.com/Alex-Pennington/mARScom-modem/issues/18) |
| 110D-D-static-6k-wid2L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-6k-wid10L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-6k-wid12L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-9k-wid3L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-9k-wid10L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-9k-wid12L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-12k-wid2L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-12k-wid10L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-12k-wid12L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-24k-wid5L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-24k-wid10L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-24k-wid12L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-48k-wid5L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-48k-wid10L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-D-static-48k-wid12L | [#19](https://github.com/Alex-Pennington/mARScom-modem/issues/19) |
| 110D-F-19200VL-awgn | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-19200VL-poor | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-16000VL-awgn | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-16000VL-poor | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-12800VL-awgn | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-12800VL-poor | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-9600VL-awgn | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |
| 110D-F-9600VL-poor | [#20](https://github.com/Alex-Pennington/mARScom-modem/issues/20) |

## Stage 8 on-air hours

**Not started.** No on-air hours are logged.

An hour is one unbroken transmission in one direction with 3,600 s of data in one mode, the 2047 test pattern. A sum of shorter transmissions does not count. It is on-air time, not a decode result: the recordings are not decoded for this page. The JITC test procedures for MIL-STD-188-110B, Subtest 10, Table 10.4, say: "Send a 2047 test pattern from system A to system B (serial data) for 1 hour." STANAG 4539 Edition 1, Annex B, 4.6.3, says for the AWGN channel: "Each condition shall be measured for at least 15 minutes for 1.0E-4 BER, and at least 60 minutes for 1.0E-5 BER."

A transmission is whole if it was sent without a break, its recording was closed, and the recording has no gap inside it or less than 0.2 s from it. It counts if it was made at this modem commit, or at a commit that git shows to have the same source tree; its row then names that commit. A rehearsal never counts. A transmission that was stopped or still runs is not counted. The record does not say whether the signal went to an antenna or through a bench cable. 4800S is the uncoded rate that the line tables call 4800Z.

| Mode | State | Data (s) | UTC date |
|---|---|---:|---|
| 75S | not started | - | - |
| 75L | not started | - | - |
| 150S | not started | - | - |
| 150L | not started | - | - |
| 300S | not started | - | - |
| 300L | not started | - | - |
| 600S | not started | - | - |
| 600L | not started | - | - |
| 1200S | not started | - | - |
| 1200L | not started | - | - |
| 2400S | not started | - | - |
| 2400L | not started | - | - |
| 4800S | not started | - | - |
| C3200US | not started | - | - |
| C3200VS | not started | - | - |
| C3200S | not started | - | - |
| C3200M | not started | - | - |
| C3200L | not started | - | - |
| C3200VL | not started | - | - |
| C4800US | not started | - | - |
| C4800VS | not started | - | - |
| C4800S | not started | - | - |
| C4800M | not started | - | - |
| C4800L | not started | - | - |
| C4800VL | not started | - | - |
| C6400US | not started | - | - |
| C6400VS | not started | - | - |
| C6400S | not started | - | - |
| C6400M | not started | - | - |
| C6400L | not started | - | - |
| C6400VL | not started | - | - |
| C8000US | not started | - | - |
| C8000VS | not started | - | - |
| C8000S | not started | - | - |
| C8000M | not started | - | - |
| C8000L | not started | - | - |
| C8000VL | not started | - | - |
| C9600US | not started | - | - |
| C9600VS | not started | - | - |
| C9600S | not started | - | - |
| C9600M | not started | - | - |
| C9600L | not started | - | - |
| C9600VL | not started | - | - |
| C12800US | not started | - | - |
| D0S | not started | - | - |
| D0M | not started | - | - |
| D0L | not started | - | - |
| D1U | not started | - | - |
| D1S | not started | - | - |
| D1M | not started | - | - |
| D1L | not started | - | - |
| D2U | not started | - | - |
| D2S | not started | - | - |
| D2M | not started | - | - |
| D2L | not started | - | - |
| D3U | not started | - | - |
| D3S | not started | - | - |
| D3M | not started | - | - |
| D3L | not started | - | - |
| D4U | not started | - | - |
| D4S | not started | - | - |
| D4M | not started | - | - |
| D4L | not started | - | - |
| D5U | not started | - | - |
| D5S | not started | - | - |
| D5M | not started | - | - |
| D5L | not started | - | - |
| D6U | not started | - | - |
| D6S | not started | - | - |
| D6M | not started | - | - |
| D6L | not started | - | - |
| D7U | not started | - | - |
| D7S | not started | - | - |
| D7M | not started | - | - |
| D7L | not started | - | - |
| D8U | not started | - | - |
| D8S | not started | - | - |
| D8M | not started | - | - |
| D8L | not started | - | - |
| D9U | not started | - | - |
| D9S | not started | - | - |
| D9M | not started | - | - |
| D9L | not started | - | - |
| D10U | not started | - | - |
| D10S | not started | - | - |
| D10M | not started | - | - |
| D10L | not started | - | - |
| D11U | not started | - | - |
| D11S | not started | - | - |
| D11M | not started | - | - |
| D11L | not started | - | - |
| D12U | not started | - | - |
| D12S | not started | - | - |
| D12M | not started | - | - |
| D12L | not started | - | - |
| D13U | not started | - | - |
| D13S | not started | - | - |
| D13M | not started | - | - |
| D13L | not started | - | - |
