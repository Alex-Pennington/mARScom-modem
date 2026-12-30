# 604hv · A sole proposal changes an incomplete return

December 30, 2026 · Sindri · P0 I01 / I03 / I20 / R03 · preliminary local veto

**Do not promote 604ht.** One of eight historical pairs fails the
[frozen fragment check](arm604hu-results.md#next-check-604hv).
On high 34126403 a sole shared proposal replaced word 3. It
corrected 23 errors in the last five of 20 returned bytes, with
160 of 224 payload bits released. Neither arm found EOM. Despite
the improvement, any change to an incomplete return fails the
predeclared limit. This is neither a new wrong delivery nor a
recovery. Keep the original #104 primary separate and unchanged.

| Seed | dB | Result on both arms | Returned errors stock → joint |
|---|---:|---|---:|
| 29126412 | −3 | wrong at 320 bits | 24 → 24 |
| 29126415 | −3 | wrong at 280 bits | 50 → 50 |
| 29126416 | −3 | wrong at 320 bits | 16 → 16 |
| 29126417 | −3 | wrong at 208 bits | 21 → 21 |
| 29126423 | −3 | incomplete, 40 bits | 0 → 0 |
| 29126423 | +8 | exact, 384 bits | 0 → 0 |
| 34126403 | +8 | incomplete, 160 bits | 23 → 0 |
| 34126403 | −3 | empty | unavailable |

Stock agrees with [604ad](shared604ad-results.md),
[604ac](fragment604ac-results.md) and [604fb](stop604fb-results.md).
No state, block count or marker changes. The only other vote
was on 29126417 word 5, a four-item list that kept stock. None
of the five damaged words on the first four rows entered the
joint test. This agrees with [604ae](coverage604ae-results.md)
and its evidence of nonzero delay recovery. Loosening a score
margin cannot repair words outside the test.

All four earlier singleton votes in 604ht kept stock. This
fifth observation demonstrates a replacement without a contest.
It does not estimate its probability. Counting only competed
votes would omit this intervention and none of the three local
exact gains in the logs. That retrospective observation does
not validate a modified receiver or protect fragments in general.

Run from tests/wid0_integrity with the [604ht setup](screen604ht-results.md#reproduction).
The [diagnostic](history604hv.py) checks the expected veto explicitly.
The workload build with extra gap logging gave the table. The
plain research binary independently matched the two 34126403
normalized returns, including bytes, and the singleton decision.
All 13 targeted tests passed. Synthetic x86_64, no native regrade.

~~~sh
python3 -B -m unittest test_history604hv test_screen604ht test_screen604hs test_joint604hr
python3 -B history604hv.py
~~~

## Next check 604hw

Sindri · P0 I01 / R03. Identify whether the residual 17-bit
error on 4903594 word 7 and 23-bit error on 4908586 word 2
arise before or during same-training agreement. Count true
words per view and at their intersection, paired by training
path. Contrast with 4805684 word 2 and 39126404 word 2 as
positive controls. Require all 1,536 paired paths at each word,
original receiver parity, and both controls reachable.
Treat missing truth in either view differently from truth in
both views on disjoint paths. Do not feed reference into voting.
