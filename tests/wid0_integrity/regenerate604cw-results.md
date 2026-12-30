# 604cw · Refined labels improve proximity but miss one required arm

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject this list replacement.** On 29126417/0, regenerating from
the refined word brings the closest proposal from 12 to four errors
in both arms. The new leaders still have 19 errors. On 29126412/3
the flat arm never gets within ten errors in the first 64. No path
test or fresh 32126442 replay under this hypothesis.

[Plan](spread604cv-results.md#next-check-604cw) ·
[code](regenerate604cw.py) · [tests](test_regenerate604cw.py).
On the same 604ao correlations use the original per-symbol finger
mask twice. Re-encode the original global leader to train the second
pass. Each list has 24 paths per state, 1,536 distinct words sorted by
descending soft score then descending packed word. Check the scores
by re-encoding and verify the leader with width two. Grade against
truth only after selection. Entries are native / flat at −3 dB.

| Seed / block | Original minimum errors in 64 | Revised minimum | New within ten | Revised leader errors |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 13 / 11 | 9 / 11 | 1 / 0 | 25 / 25 |
| 29126415 / 0 | 6 / 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| 29126415 / 4 | 13 / 11 | 10 / 13 | 0 / 0 | 20 / 18 |
| 29126416 / 2 | 0 / 0 | 0 / 0 | 3 / 0 | 28 / 9 |
| 29126417 / 0 | 12 / 12 | 4 / 4 | 2 / 1 | 19 / 19 |

New means in the revised first 64 and absent from the entire
original list. The exact word on 29126415/0 was already represented.
All five matched +8 dB blocks retain exact leaders in both arms.
Four selected signals, paired arms, no independent delivery result.
These ranks precede the receiver's timing-based recovery search.

## Reproduce

Reuse [604ao observations](labels604ao-results.md) as D.
Python 3.12.16, NumPy 2.3.5, Linux x86_64. Keep arrays outside Git.

~~~sh
P=tests/wid0_integrity
C=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B "$P/regenerate604cw.py" "$D" "$C"
(cd "$P" && python3 -B -m unittest test_regenerate604cw)
~~~

## Next check 604cx

Sindri, I01 / R03. [604ap](union604ap-results.md) found complementary
coverage on 29126412. Interleave 32 refined native-mask proposals
with 32 original-label union-mask proposals, refined first. Skip
duplicates and continue alternating through the lists to 64 unique
entries. Use the same two target blocks and both arms. Require at
least one new word within ten errors on each, retain all previously
exact top-64 words and exact high controls. On failure separate source
omission from budget by recording the earliest eligible rank for each
source without changing the cutoff. Keep 32126442 held out.
