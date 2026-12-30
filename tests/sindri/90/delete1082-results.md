# 1082 · Removing repeat 1 separates rolling and terminal choices

December 30 · Sindri · P0 I22 Playback · Preliminary [deletion test](compare1081-results.md#next-check-1082).
The [driver](delete1082.py) zeros a repeat before clipping, checks
the sum by explicit deletion and recomputes both decodes. Each cell
gives rolling / terminal bit errors on 10500102. The three- and
seven-error words match the frozen rivals byte for byte wherever
selected. Eight denotes a word outside that set.

| Feedback · n | Full | Omit 0 | Omit 1 | Omit 2 | Omit 3 |
|---|---|---|---|---|---|
| Half · 1 | 3 / 3 | 8 / 8 | 8 / 0 | 7 / 7 | 3 / 3 |
| Half · 2 | 0 / 0 | 0 / 0 | 8 / 0 | 7 / 7 | 3 / 3 |
| Half · 8 | 0 / 0 | 0 / 0 | 8 / 0 | 0 / 0 | 0 / 0 |
| Quarter · 1, 2, 8 each | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

No ties among the three fixed words. At half, omitting repeat 1
leaves truth ahead of both rivals at every level yet rolling picks
an unlisted word each time. At half n=1 without repeat 0 both
decoders go outside the set. All other choices match the predicted
minimum. Half loses four exact rolling and two terminal results
across eight deletions with exact full inputs. Quarter meets the
stated stability condition on all 12 deletions. These stress tests
are dependent. No general stability or delivery claim.

After [1050 setup](fresh1050-results.md#reproduction), require exact
choices, costs by sign and counts as above.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/delete1082.py "$D/cache1050"
~~~

## Next check 1083

Compare the actual eight-error words bytewise across the four
outlying deletions. Add each distinct word to the cost comparison.
Check whether a lower terminal cost explains both rolling and
terminal choices. Separate strict loss, tie and unlisted decisions.
Do not count repeated bytes as independent evidence.
