# 603ag · No fresh exact gain

December 29 · Sindri · P0 I20 · **Inconclusive.** End the
[frozen screen](restrict603af-results.md#frozen-fresh-check-603ag)
without extending the panel. Same waveform per pair. Stock factor 2
against the unchanged 603af combination on Linux x86_64.

| Fresh pairs | Both exact | Both missing | Gains / losses / new wrong |
|---|---:|---:|---|
| Eight weak dual | 2 | 6 | 0 / 0 / 0 |
| Two strong | 2 | 0 | 0 / 0 / 0 |
| Two filtered nulls | 0 | 2 | 0 / 0 / 0 |

No endpoint differences or wrong EOM deliveries. Weak exacts
29123002 and 29123005 at bits 160 and 224. Strong exacts at 144
and 200. No alternate-loss substitution. Only 29123007 exercised
recovery, with one edit and one veto. Its partial bytes changed while
both EOM flags remained false. Count neither as a delivery.
Summed receiver CPU 9.174 s stock and 9.322 s trial, maximum shared
process high-water mark 12,928 KiB. Descriptive single run only.

No evidence of independent improvement here. Keep the selected
603af repairs separate. No ARM qualification or production change.

## Reproduction

Use [603af](restrict603af-results.md) setup through building the probe.
The measured screen reused that executable. To build it alone in
the order523 scratch directory and run the [driver](fresh603ag.py)

```sh
python3 -B -c 'from restrict603af import build,restrict,Path;build(Path("restrict603af"),restrict)'
python3 -B -m unittest test_fresh603ag
python3 -B "$PYTHONPATH/fresh603ag.py" restrict603af/probe
```

Use an unused destination for a new build. Require exact decisions,
markers, one unequal incomplete pair and inconclusive. Costs vary.

## Next check 603ah

On 29123007 only, compare stock, original veto and trial. Align
only the common prefix within the transmitted payload. Count errors
repaired, introduced and beyond-payload bytes separately. Require
matching prior EOM flags and unequal stock/trial bytes. Check how
often equally missing stock and endpoint-locked outputs differed in
the archived #39 primary pairs. Separate unequal lengths and count
only common in-payload changes. No new seeds, no delivery credit.
