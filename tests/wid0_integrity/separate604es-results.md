# 604es · Local noise relief repairs both words, but the complement stops both messages

December 30, 2026 · Sindri · P0 I01 / R03 / R05 · preliminary

**Local sensitivity reproduced on two separate damaged signals.**
Moving only block 6 from the −5 dB to the +8 dB noise scale
clears 19 and 21 stock errors with no new wrong bits. Both
originally exact controls stay exact under all four conditions.
Reducing noise outside block 6 instead stops both damaged
messages after six decoded blocks. These missing endpoints prevent
an isolated comparison of delivered words for that intervention.

[Plan](partition604er-results.md#next-check-604es) ·
[selector and replay](separate604es.py) · [tests](test_separate604es.py)

| Source order / seed | Payload bits | Original | Block 6 only | Rest only | Uniform +8 dB |
|---|---:|---|---|---|---|
| ARM / 4802604 | 384 | 19 wrong | Exact | No EOM, 6 blocks | No EOM, 11 blocks |
| ARM / 4803252 | 368 | Exact | Exact | Exact | Exact |
| x86 / 4908437 | 344 | 21 wrong | Exact | No EOM, 6 blocks | Exact |
| x86 / 4908279 | 280 | Exact | Exact | Exact | Exact |

All 16 stock signals acquired and identified. Each marked endpoint
matches the transmitted length. The flat phase comparison also
stops twice after six blocks, but gives exact delivery for 4802604
at uniform +8 dB. Its original errors were 13 and 26 respectively.
No missing endpoint counts as a repair.

The four signals are disjoint from the 103 earlier word comparisons,
selected by known archive strata. All have +6 dB path imbalance.
Every original stock record matched its archive. Every mixed
prefilter sample matched the corresponding uniform sample. These
local x86_64 interventions use source draw order. They provide
neither native ARM validation nor a decoder improvement.
No change to production, submission or release decision.

## Reproduce

Use X and B from [604er](partition604er-results.md#reproduce).
To build just the intervention executable in an empty B, use
the command below. Require exact roster, sample checks, counts
and dispositions. Four targeted tests passed.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
test -x "$B/partition604er" || PYTHONPATH="$P" python3 -B -c 'from partition604er import Path, sys, build
build(Path(sys.argv[1]))' "$B/partition604er"
python3 -B "$P/separate604es.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_separate604es test_partition604er)
~~~

## Next check 604et

Sindri, I01 / R05. Trace both six-block stops against their original
wrong deliveries and the 4802604 uniform +8 dB missing EOM against
the flat control. Verify waveform bytes and both receiver records
against 604er before interpreting. Separate early exit, weak
disagreement, pending release and a decoded but damaged marker.
Count payload and marker bit errors through the first, refined
and final words. Require full exact payload and EOM for any
recovery claim. Preserve the weak guard and keep 32126442 sealed.
