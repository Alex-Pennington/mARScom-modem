# 891 · The burst log and accepted verdict carry different quality scores

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/61fcd2dce81c6a723e4868e127ad2fb1aa1597f3/SINDRI_STATUS.md)

**Keep the two scores separate.** On local [#100 rep/0](arm808-results.md),
the burst score falls by 16.28 dB even on intact audio. On the noisy
input the weakest delivered block improves by 0.23 dB and 14 stream
errors disappear. The level-matched clean input gains 28.63 dB in
the weakest block score. All 22 records pass in every arm, with
unchanged burst and block floors of 1.5 and 0.5 dB. The file path
is unchanged. Retain the [full-level veto](half835-results.md).

| 8030101 | Burst stock → trial dB | Minimum delivered block stock → trial dB | Stream errors |
|---|---|---|---|
| Intact | 36.131 → 19.855 | 40.000 → 36.750 | 0 → 0 |
| Noisy | 36.131 → 19.855 | 0.671 → 0.904 | 14 → 0 |
| Level matched | 36.131 → 19.855 | 8.118 → 36.750 | 0 → 0 |

In the [stream log](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L2061-L2065)
the final score uses the [early probe span](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L1187-L1204).
The [stream callback](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L2003-L2007)
passes block quality. The [minimum for nonempty deliveries](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L727-L734)
is eligible for the [TCP verdict](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L594-L608).
These are projections from verified local harness records and pinned
source. No TCP capture, UI attribution, new ARM result or field claim.

## Reproduction

Use the [pinned rep/0 instructions](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/c52ef8c53ef426c29b9af692cec376eaae7230ea/workloads/marscom-modem/sindri-150s-gain-arm64/README.md#L45-L57)
on Linux x86_64 with GCC 14.2 and Python 3.12. Set SOURCE to that
workload folder and d to its scratch directory. Reuse an existing
rep/0 output when available. From the modem checkout run

```sh
python3 -B tests/sindri/90/quality891.py "$SOURCE" "$d/out"
```

Require the [audit](quality891.py) and workload verifier to pass,
counts exact and scores within 0.001 dB. Next partition the early
probe error to test whether a short transient explains the drop.
