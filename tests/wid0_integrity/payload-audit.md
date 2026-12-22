# WID 0 SHORT · errors hidden by unchanged delivery categories

December 22, 2026 · exploratory reanalysis of the [local 470 panel](predictive-results.md). Retain stock factor 2. The frozen [Sindri study](POOL_ENDPOINT.md) and its acceptance rules are unchanged. No fleet data or fresh validation seeds enter this analysis.

## What changed

Compare stock with L, which takes the predictive receiver P only when EOM flags and end positions match. Across the original 864 weak two-path cases L gained four exact deliveries, lost none and introduced no newly wrong deliveries. Its other 65 wrong deliveries stayed wrong. Nine single-path wrongs also stayed wrong. Of these 74 pairs, 17 had different payload bytes at the correct end position with valid identification on both arms. Neither the 108 strong controls nor the 48 noise controls produced such a pair.

| Changed wrong-to-wrong pairs only | Pairs | Fewer / same / more errors | Stock → L bit errors | Repaired / introduced bits |
|---|---:|---:|---:|---:|
| Two paths at −3 dB | 14 | 9 / 2 / 3 | 319 → 257 | 176 / 114 |
| Single path at −3 dB | 3 | 1 / 0 / 2 | 71 → 57 | 38 / 24 |

Every changed wrong-to-wrong pair both repaired and introduced errors. All introduced errors fell in 40-bit blocks already carrying stock errors, counting only payload bits in the partial tail. A second calculation using sets of erroneous bit indices agreed with the block counts. These conditional counts describe error redistribution. They cannot estimate unconditional BER or establish a new delivery failure under the frozen rule.

## Why the five regressions occurred

Targeted paired replays reproduced the archived bytes and receiver metadata. In each case a single proposed overwrite improved the stock word but left errors. The held-out score difference was negative, so P kept the more corrupted pre-override word. L accepted it because the endpoint stayed fixed. Block numbering starts at zero.

| Seed | Path model | Block | Stock → L errors | Signed delay, samples | Predictive difference |
|---|---|---:|---:|---:|---:|
| 4700182 | dual | 0 | 4 → 17 | −10 | −0.009597 |
| 4700202 | dual | 7 | 19 → 23 | −19 | −0.031088 |
| 4700784 | dual | 2 | 18 → 24 | −18 | −0.026075 |
| 4700985 | single | 6 | 22 → 28 | −29 | −0.021073 |
| 4701030 | single | 1 | 21 → 22 | −25 | −0.020739 |

For all three dual regressions the absolute delay was within one sample of modeled spacing (10, 19, 19). The two single-path controls had no injected second tap. Together these counterexamples rule out a gross delay error as a necessary condition for this failure. They do not establish that agreement predicts safety. The next diagnostic should compare rejected partial repairs with prevented destructive overrides across all proposals, including controls, before freezing any new receiver rule for disjoint seeds.

## Reproduce privately

Use the scripts at 9712af8f9911790a33c5df6983c37dfbd1ddc661 under tests/wid0_integrity. In the original scratch directory with the scripts on PYTHONPATH, use the archived predictive.jsonl and predictive-diagnostic/check from [the original build](predictive-results.md#reproduction). Linux x86_64, Python 3.12.16, g++ 14.2.0, C++17 -O2. The archive matched its full SHA-256 and timing-independent digest in that report. No panel regeneration is needed. To build the diagnostic from an existing predictive directory, call predictive_failures.build_diag() in a fresh scratch copy.

```sh
python3 -m unittest -v test_payload_audit test_pool_gate
python3 "$scripts/payload_audit.py" predictive.jsonl
python3 - <<'PY'
import json
from predictive_failures import explain
for row in map(json.loads, open('predictive.jsonl')):
    if row[0][0] in (4700182, 4700202, 4700784, 4700985, 4701030):
        print(explain(row))
PY
```

All three tests passed. The independent Python implementation of the synthetic payload generator matched the local smoke and all 16 saved pilot references, and reproduced all 1,116 archived pairs' status labels. Invented outcomes exercised 1,418 task slots. This checks analysis plumbing only.

For the pool, reconcile the private exports with controller digests and run pool_gate.py first. Resolve bridge discrepancies before interpreting any effects. Run `python3 "$scripts/payload_audit.py" ARM_EXPORT X86_EXPORT` on the same verified directories. It separates primary, pilot, bridge, smoke and controls, checks reference bytes against seeds and reports aggregate stock-to-L counts. An absent counter means zero. Keep private receipts and raw diagnostics outside Git. Do not combine local and pool estimates.
