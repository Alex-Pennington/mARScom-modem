# WID 0 SHORT · protecting clean words versus recovering partial repairs

December 22, 2026. Retain factor 2 and reject the five proposed exceptions to predictive blocking. This is a retrospective block diagnostic. No receiver, workload or frozen study decision changed.

## Where the predictive check helps

The five [known regressions](payload-audit.md) all had a helpful proposed override that still left a wrong payload. The normal predictive check P estimated path gains from two neighboring Walsh symbols on each side, with the guard retained. All five proposals scored worse at **each** of the three timing positions (−1, 0, +1 sample). Doubling the gain window still rejected all five at center. Using one symbol per side and requiring positive scores at all three positions recovered only 4700182 (17 → 4 errors). That same exception accepted a destructive change on the marker block of 4700083 (0 → 20 errors). Those 20 are block errors, not a count of newly delivered wrong bits.

We traced every changed-word proposal on P's trajectory in two archived panels. Positive held-out improvement accepts the override. Each event compares the original refined word with the proposed stock replacement against known synthetic bits. Correctness includes marker and padding in the 40-bit word. A positive saved-bit count favors applying the override instead of retaining the original.

| Panel and decision | Proposals | Better / worse / tied | Clean words damaged | Words fully repaired | Bits saved if applied |
|---|---:|---:|---:|---:|---:|
| 470 blocked | 46 | 15 / 28 / 3 | 10 | 1 | −204 |
| 470 accepted | 26 | 19 / 6 / 1 | 1 | 13 | +243 |
| 471 blocked | 32 | 14 / 18 / 0 | 6 | 0 | −125 |
| 471 accepted | 18 | 13 / 5 / 0 | 0 | 11 | +208 |

P blocked 16 of 17 clean-word destructions and accepted 24 of 25 full repairs. The exception that damaged a clean word was 4700096 (0 → 9). The lost full repair was 4701004 (22 → 0). Both were missing under both decoders. Among the 62 blocked proposals starting from corrupt words, 29 improved, 30 worsened and three tied. Applying those 62 changes would add 19 errors on 470 and remove three on 471. Protecting clean words accounts for 313 of the 329 net errors avoided by blocking. Initial correctness is an offline label unavailable to the receiver.

## Exceptions tested only on blocked proposals

Each table entry gives improved / worsened blocks and net bits saved. Require more improvements than regressions, positive net savings and zero clean-word damage on both panels. No rule qualified. Timing comparisons use the default gain window unless specified.

| Accept blocked change when | 470 exploratory | 471 archived check |
|---|---:|---:|
| Each word's best prediction across timing favors the proposal | 0 / 1, −8 | 1 / 0, +4 |
| Any common timing favors it | 1 / 4, −17 | 3 / 0, +7 |
| All three favor it using one neighbor per side | 3 / 5, +4 | 1 / 3, −12 |
| Four neighbors per side favor it at center | 2 / 3, +10 | 4 / 2, +3 |
| Fitted score advantage at least 0.015 | 7 / 5, +21 | 6 / 6, −5 |

The second and third rules each damaged one clean word on 470. The margin rule recovered 4700202 and 4700784 but failed on the second panel. No threshold tuning on 471. Its seeds were disjoint but the panel had been analyzed previously for other endpoints. This is not fresh confirmation. There were no qualifying exceptions to advance to a new seed trial.

## Reproduction and limits

Scripts frozen at 6a5fbf7dd92728b1a4fd82a9f9fd5cdd29191c8a before the 471 trace. Use the existing private [predictive](predictive-results.md) build and [EOM](eom-results.md) archive in a scratch directory with no timing-check directory. Set scripts to the absolute tests/wid0_integrity directory and PYTHONPATH to it. Linux x86_64, Python 3.12.16, g++ 14.2.0 C++17 -O2, factor 2. Use Python assertions. No new panel generation.

```sh
python3 "$scripts/timing_probe.py" 470 > timing470.jsonl
python3 "$scripts/timing_report.py" 470 timing470.jsonl
python3 "$scripts/timing_probe.py" 471 > timing471.jsonl
python3 "$scripts/timing_report.py" 471 timing471.jsonl
```

Both input hashes matched. Only proposal-bearing cases ran (67 and 46 of 1,116 each). P metadata, proposal and rejection counts and seed-derived reference bytes matched, plus P output bytes where preserved on 470. The 122 events comprised 111 dual and 11 single-path events, none from noise. All had reference labels. Outputs are private. SHA-256 in panel order:

- 2ff60eb1a711a5813af8d0e7c59ab2ad11654fb85f4b5d2e234b977044490efa
- 1eadd5d31c8656f4ffd13287e146870bff6581bf757b9ee1ef7fba3187261204

Events can share a seed. Local counterfactuals do not propagate altered decisions to later blocks. Do not infer message gains, independent error probabilities or runtime from this instrumentation. Next test whether independent first-pass and refined path agreement identifies clean words before overriding, with a separate diagnostic for corrupt-to-corrupt changes. Require disjoint seeds and paired message controls for any surviving rule. Keep Sindri study 01 separate.
