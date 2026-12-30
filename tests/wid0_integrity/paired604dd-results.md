# 604dd · Different searches, identical scores on shared words

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Agreement on a changed word keeps both selected repairs and vetoes
both changed-wrong blocks.** But every word visited by both arms gets
exactly the same native score. The comparison measures sensitivity
to search coverage. It supplies no independent evidence of correctness.

[Plan](challenge604dc-results.md#next-check-604dd) ·
[paired reconstruction](paired604dd.py) · [tests](test_paired604dd.py).
Rebuild every native set, 64 additions and both expansions from the
604db and 604dc queries. Ignore any cached word outside actual visits.
Check selected word identity. Abstain unless both arms change to the
same packed word. Both incumbents match on all eight blocks.

| Seed / block | Shared starts of 64 | Shared visits | Native / flat visits | Result after agreement |
|---|---:|---:|---:|---|
| 29126412 / 3 | 25 | 18,628 | 39,369 / 40,247 | 24 → 0 |
| 29126415 / 0 | 17 | 16,960 | 39,478 / 40,026 | 23 unchanged |
| 29126415 / 4 | 9 | 11,455 | 40,290 / 39,401 | Veto, 27 remain |
| 29126416 / 2 | 25 | 21,609 | 39,965 / 39,901 | 16 unchanged |
| 29126417 / 0 | 27 | 22,814 | 40,278 / 39,372 | 21 → 0 |
| 30126424 / 3 | 39 | 21,123 | 39,198 / 40,147 | Exact retained |
| 30126424 / 4 | 54 | 29,326 | 35,222 / 34,706 | Exact retained |
| 30126424 / 8 | 45 | 28,088 | 39,324 / 38,514 | Veto, 16 remain |

On 29126415/4 only the native arm visited its newly preferred wrong
word. On 30126424/8 neither arm visited the other's wrong winner.
No differences in the shared scores explain the disagreement. This
rule was motivated by these failures. Five synthetic signals, one
discovery and no prospective trial. No receiver or delivery change.

## Reproduce

After [604db](prune604db-results.md#reproduce) and
[604dc](challenge604dc-results.md#reproduce) use B and N unchanged.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/paired604dd.py" "$B" "$N"
(cd "$P" && python3 -B -m unittest test_paired604dd)
~~~

## Next check 604de

Sindri, I01 / I04. Challenge changed-word agreement on the four
separate −3 dB [604ar](repair604ar-results.md) cases at the specific
changed calls 4802051/1 and 4906577/4 (exact), 4802654/4 and
4903793/1 (wrong). Use the archived draw order on local x86, verify
native stock parity, retain native absent a matching endpoint,
incumbent, call and identical changed winner on both arms.
Require a correction on a wrong case, no lost exact word and no
changed wrong. Report ineligible cases. These known false-agreement
controls challenge a new search, not a new random sample. No
automatic escalation from word-level evidence.
