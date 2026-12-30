# 603ai · One damaged prefix remains and one marker returns

December 29 · Sindri · P0 I20 · Preliminary [selected diagnostic](fragment603ah-results.md#next-check-603ai).
Both ARM-origin rows reproduced the archived stock and original
veto records locally with draw order 1. All acquired and identified
the signal. Compare only transmitted bytes before the known marker.

| Seed | Payload | Stock / veto / trial payload errors | Marker errors at expected position | Trial outcome |
|---|---:|---|---|---|
| 4804461 | 31 bytes | 0 / 4 / 4 | 15 / 15 / 15 | No EOM, 35 bytes |
| 4808248 | 21 bytes | 0 / 2 / 0 | 9 / 17 / exact EOM | Exact at bit 168 |

Both baselines had no EOM on both seeds and returned the payload
length plus four bytes. The first check stopped on an assumption
that the trial would have no EOM too. The [corrected driver](prefix603ai.py)
checks that assumption only on the baselines and measures the trial.
For exact EOM the returned bytes exclude the marker. On 4804461
the stock and veto marker error **counts** agree, which does not
establish equal marker bits. Four wrong payload bits in block 6
remain in the trial. Reject prefix preservation. The 4808248 recovery
is selected and cannot change the [603ag decision](fresh603ag-results.md).

## Receiver boundary

At [the research pin](https://github.com/Alex-Pennington/mARScom-modem/blob/0f9675a6642f9932537d3e6bb5a402768e5c00b3/tools/live_110d.py#L116-L131)
the feed formatter includes bytes with complete=false and verdict
no-eom when DCD and nonempty data are supplied without a marker.
An [in-memory test](test_prefix603ai.py) verified retention, journal
status and verdict with synthetic inputs of 21, 25 and 35 bytes.
The separate [LAN callback](https://github.com/Alex-Pennington/mARScom-modem/blob/0f9675a6642f9932537d3e6bb5a402768e5c00b3/third_party/m110-modem/m110_lan/main.cpp#L2500-L2536)
accepts nonempty blocks for transport with a distinct NO_EOM verdict.
See [result handling](https://github.com/Alex-Pennington/mARScom-modem/blob/0f9675a6642f9932537d3e6bb5a402768e5c00b3/third_party/m110-modem/m110_lan/main.cpp#L667-L690).
No live transport, client acceptance or field behavior was tested.
The frozen EOM classification is unchanged.

After [603ah setup](fragment603ah-results.md) require exact table.

```sh
python3 -B -m unittest test_prefix603ai
python3 -B "$PYTHONPATH/prefix603ai.py" "$PWD/wid0-exports" restrict603af/probe
```

## Next check 603aj

On archived locked L, measure the trade if stock bytes are retained
whenever both endpoints are missing. Require unchanged frozen EOM
decisions. Quantify exact common prefixes protected versus forfeited,
introduced versus repaired errors, and payload versus tail differences.
Separate the subset covering all payload bytes. Do not extrapolate
to 603af, which can change the endpoint. No new package or queue.
