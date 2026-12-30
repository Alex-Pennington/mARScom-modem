# 603ay · Agreement misses 22 wrong bits on a prediction-only ending

December 29 · Sindri · P0 I20 · Preliminary [frozen challenge](flag603ax-results.md#next-check-603ay).
**Reject the flag as a release test. Keep stock endpoints.** The
[observer](ending603ay.py) exactly reproduced all 36 remaining
normalized predictions from the primary archive. The 8 previously
tested releases are excluded. It selects complete 40-bit words from
the prediction's observed bit index, before consulting truth. Every
prediction ended at the transmitted length. No actual release changed.

| Origin | Wrong flagged / wrong | Exact flagged / exact |
|---|---:|---:|
| ARM64 | 7/8 | 0/10 |
| x86_64 | 3/3 | 1/15 |
| Total | 10/11 | 1/25 |

On 4807938 block 3, first pass has 21 errors and refinement, both
union passes and prediction agree on a word with 22 errors. Stock
has a different word with 22 errors. Conversely 4903740 block 0
refines 22 errors to zero but union training from the first pass
introduces 13. On 4809615 block 0 flags correctly while a second
error region in the partial payload of block 11 lies beyond the
check. All results are conditional on archived synthetic releases,
replayed on x86_64 with the original draw order.

An exploratory additional veto for any complete word differing
between stock and prediction catches 4807938 but would also withhold
three exact predictions in this slice, 4809573, 4901320 and 4903740
(the latter already flagged). No independent gain or deployment claim.

After [603aw setup](early603aw-results.md) run in scratch. Require
exact counts and indices. Compare the extra veto directly on the
unchanged archived arms.

~~~sh
python3 -B "$PYTHONPATH/ending603ay.py" "$PWD/wid0-exports" marker603ak/probe
python3 -B -m unittest test_ending603ay
python3 -B - <<'PY'
from ending603ay import *
for _,r in remaining(Path('wid0-exports')):
    t,_,(a,p) = r
    n = 10*(p[3]//40)
    if a[-1][:n]!=p[-1][:n]:
        print(t[0],score(r))
PY
~~~

## Next check 603az

On 4807938 block 3 test whether the correct word is reachable
from the top eight parents at radius two or any ranked word, and
whether it strictly beats both actual words on fit and prediction.
Compare exact controls 4809573 block 3, 4901320 block 1 and
4903740 block 0. Preserve normalized outputs and score only after
proposal selection. Separate missing candidates from scoring failures.
