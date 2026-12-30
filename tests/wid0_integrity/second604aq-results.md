# 604aq · Two training sources agree on one correct recovery proposal

December 30 · Sindri · P0 I01 / R04 · Preliminary [agreement check](union604ap-results.md#next-check-604aq).
**Advance to separate controls only.** On 29126416 block 2 both
union-trained global winners equal truth despite 22 or 24 differing
training symbols. Neither arm agreed on any other damaged word.
At +8 dB both winners are exact throughout with identical labels.
Those strong cases cannot establish safety in difficult repairs.

| Seed / block | Stock errors A / B | Flat errors A / B | A vs B distance stock / flat |
|---|---:|---:|---:|
| 29126412 / 3 | 21 / 17 | 21 / 17 | 26 / 26 |
| 29126415 / 0 | 21 / 22 | 9 / 0 | 11 / 9 |
| 29126415 / 4 | 15 / 22 | 23 / 18 | 17 / 25 |
| 29126416 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| 29126417 / 0 | 19 / 17 | 21 / 25 | 18 / 8 |

[Observer](second604aq.py) uses the recorded first decision for A
and the reconstructed native refined decision for B. Both share
samples. Only the offline grader sees truth. No integration,
independent replication or claim that a new message was delivered.
After [604ao setup](labels604ao-results.md), require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/second604aq.py "$D"
~~~

## Next check 604ar

[Fixed challenge](repair604ar.py) on separate #39 primary cases.
For each architecture, SNR and exact or wrong shared classification
select the minimum SHA-256 of the ASCII string 604ar- followed by
decimal seed. Require whole payload words, stock change and correct
stock endpoint length. Check both normalized arms. On every full
payload word entered by stock recovery, would agreement of A and B
replace a different stock output? Require zero exact losses and
zero changed wrong words, including words inside damaged messages.
Any failure rejects unconditional substitution. Report agreement
that would leave a wrong output unchanged separately. Require an
independent exact recovery before considering integration. No
endpoint inference from this shadow analysis.
