# 661 · Bind packet and marker evidence before judging completeness

December 28 · Sindri · I16 first · [Audit](bind661.py) · Preliminary local evidence

The final packet can precede or follow the native verdict. In the ten
nonempty [653](../84/end653-results.md) streams the marked LAST came
before the native verdict on all four intact or true short messages.
On both cuts the last 90 bytes followed the verdict. Both unmarked
controls ended with an empty LAST after the verdict. The two noisy
rejections split one each way. Retain both observations until close.
A late result alone does not establish that a burst was cut.

In separate single-burst processes the ten observations shared only four
distinct (trace ID, final packet ID) pairs. Two pairs mapped to conflicting
marker or quality evidence. The audit scopes the join by recording,
checks packet order and length, prior bytes, native, host and close
status and matches final packet IDs by position. It cannot establish
a wire ID from the trace alone. No evidence of collisions within a
running modem. A receiver would need session and burst context.
The recording digest is an offline key only.

## Stream successes by terminal evidence

| Retained arms | Evidence | Exact | Correct prefix | Zero extension | Corrupt |
|---|---|---:|---:|---:|---:|
| [657](terminal657-results.md), 84 | sequence | 24 | 0 | 0 | 4 |
| 657 | heuristic only | 2 | 0 | 0 | 0 |
| 657 | absent | 4 | 16 | 2 | 2 |
| [659](extent659-results.md), 16 | sequence | 8 | 0 | 0 | 0 |
| 659 | heuristic only | 4 | 0 | 0 | 0 |
| 659 | absent | 0 | 2 | 0 | 0 |

**Reject a requirement for either detected ending as sufficient.** It
would withhold four exact late 1200S outputs in 657 and still allow
four I15 explicit false endings. Requiring an explicit sequence would
also lose two 657 and four 659 exact legacy arms. A passing block LAST
would keep all 24 nonexact 657 successes and both 659 prefixes.
Six wrong passing blocks in 657 preceded finish. No terminal rule can
undo those releases. These are dependent arms, not prevalence estimates.
The packet observations from 653 and the native serial block observations
from 657/659 have different interfaces and source pins. No pooled counts.

## Reproduce without new decodes

Use checked outputs from [653](../84/end653-results.md#reproduce),
[657](terminal657-results.md#reproduce-from-local-records) and
[659](extent659-results.md#reproduce), respectively the results.jsonl
file under run, the terminal657.py JSON and the extent659.py JSON lines.
With Python 3.12 from this research checkout run

```sh
python3 -B tests/sindri/90/bind661.py "$run653/results.jsonl" "$summary657" "$trace659"
```

Require exact counts. No production changes or authenticated Pi receipts.
Next compare matched 360-byte outputs from two different transmitted
lengths at one physical 1200S cut. Check sample identity first.
