# 604as · Both wrong agreements repeat the refined word

December 30 · Sindri · P0 I01 / I04 · Preliminary [bitwise comparison](repair604ar-results.md#next-check-604as).
**Retain only as a post hoc hypothesis.** Requiring the common
proposal to differ from both training words and the stock output
excludes the two false replacements. It also excludes two correct
repairs. Three correct word proposals remain in this selected set.

| Seed / block | Distance from first / refined | Stock → proposed errors | Distinct |
|---|---:|---:|---|
| 4808273 / 7 | 22 / 17 | 19 → 0 | Yes |
| 4802051 / 1 | 17 / 0 | 0 → 13 | No |
| 4802654 / 4 | 0 / 0 | 25 → 0 | No |
| 4901327 / 0 | 22 / 9 | 25 → 0 | Yes |
| 4906577 / 4 | 20 / 0 | 0 → 20 | No |
| 4903793 / 1 | 21 / 0 | 18 → 0 | No |
| 4903389 / 8 | 22 / 16 | 21 → 0 | Yes |

The [driver](echo604as.py) checks exact word identity on the seven
604ar changes and normalized archive parity. Zero distance confirms
an identical decision even when the other teacher differs. The two
methods still share observations. No new independent case, receiver
change or acceptance claim. The 4802654 overwrite remains open.

After [603bf setup](exposed603bf-results.md) require exact table.

~~~sh
python3 -B "$PYTHONPATH/echo604as.py" "$PWD/wid0-exports" exposed603bf/probe
python3 -B -m unittest test_echo604as
~~~

## Next check 604at

[Holdout](hold604at.py) takes the second seed by the fixed 604ar
digest order for each −5 and −3 dB cell, eight different messages.
Use identical stock-call scope. Require both archive matches per
seed, at least one exact word repair and no exact loss or changed
wrong word. Reject on any harm and record no exposure separately.
No substitution in the receiver. These archived cases are disjoint
from discovery but cannot substitute for fresh integration tests.
