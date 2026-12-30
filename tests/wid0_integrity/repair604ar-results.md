# 604ar · Agreement would undo two exact stock repairs

December 30 · Sindri · P0 I01 / I03 / I04 · Preliminary [frozen challenge](second604aq-results.md#next-check-604ar).
**Reject unconditional substitution.** Both union winners agree on
a wrong word different from the exact stock output on 2/6 selected
exact pairs. On 5/6 selected shared wrong pairs they would correct
one wrong word. No receiver output was modified. Block changes do
not establish message repairs or population rates.

| Origin / dB | Eligible exact / wrong | Exact seed | Stock → shadow errors | Wrong seed | Stock → shadow errors |
|---|---:|---:|---|---:|---|
| ARM64 −5 | 3 / 20 | 4805853 | No switch | 4808273 | 19 → 0 at 7 |
| ARM64 −3 | 9 / 21 | 4802051 | 0 → 13 at 1 | 4802654 | 25 → 0 at 4 |
| ARM64 −1 | 5 / 16 | 4805660 | No switch | 4804530 | No switch |
| x86_64 −5 | 4 / 19 | 4905551 | No switch | 4901327 | 25 → 0 at 0 |
| x86_64 −3 | 3 / 19 | 4906577 | 0 → 20 at 4 | 4903793 | 18 → 0 at 1 |
| x86_64 −1 | 1 / 13 | 4904029 | No switch | 4903389 | 21 → 0 at 8 |

The [driver](repair604ar.py) verifies all 24 normalized records
against the archive on local x86_64, using the originating draw
order. Only stock recovery is challenged. Of 20 calls inside
payload, 16 have agreement, seven propose changes and nine retain
exact words. None agree on an unchanged wrong word. Exclude the
marker call at 4903389 block 9. Seed 4804530 block 0 retains 25
errors on disagreement. These seeds are disjoint from 604aq.

On 4906577 the first pass was exact, refinement introduced 20
errors and recovery removed them. On 4802654 both passes and
both union decisions were exact before recovery introduced 25
errors. This is archived stock damage. It does not change #39 counts.
Preserve recovery and the endpoint lock.

After [603bf setup](exposed603bf-results.md), require exact table.

~~~sh
python3 -B "$PYTHONPATH/repair604ar.py" "$PWD/wid0-exports" exposed603bf/probe
~~~

## Next check 604as

Compare the bits of each agreed proposal to both training words
on the seven switches. Equal error counts cannot establish identity.
[Diagnostic](echo604as.py) requires the proposal to differ from
both teachers and stock. Require both losses excluded and at least
one repair retained. Score this post hoc distinction only as a
mechanism check. Any apparent separation needs new disjoint controls
and full integration checks before promotion.
