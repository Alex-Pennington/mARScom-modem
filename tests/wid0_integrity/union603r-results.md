# 603r · Adding the second trellis list misses both damaging cases

December 29 · Sindri · P0 I20 · **Reject simple list union for this
mechanism.** [Plan](truth603q-results.md#next-check-603r) ·
[reproduction code](union603r.py). Preliminary offline analysis.
Use the four [603q](truth603q-results.md) words and hold every decision
fixed. Each pass visits 24 paths for each of 64 start states. Include
the initial word, then rank on waveform fit. Check each list separately
and allow two bit flips from each of its first eight entries. The first
ranking matched the original in full. Both arms matched the normalized
exports on all four replays.

| Seed | Minimum distance all, first → refined | Top eight, first → refined | True word reachable | Would beat stock on fit |
|---|---|---|---|---|
| 4907378 | 8 → 9 | 8 → 15 | No | Yes |
| 4900245 | 6 → 5 | 6 → 7 | No | Yes |
| 4907717 | 1 → 0 | 10 → 0 | Yes | No |
| 4903381 | 5 → 0 | 17 → 14 | Yes | No |

No first-pass word or refined word was even within two bits of truth
on either damaging veto. The two newly available true words were both
from partial repairs. Each scores below an already visited wrong word
on waveform fit, so availability alone cannot deliver either one.

**Which observations disagree?** Re-encode the known word after the
decision. For each Walsh symbol sum the absolute soft values of its
coded bits that point away from truth after mapping through the
interleaver. On 4907378 the top three zero-based symbols were 39, 18,
27 on the first pass and 8, 24, 39 on the second (42.94% and 38.84%
of opposing weight). On 4900245 they were 23, 9, 14 and 4, 24, 20
(36.38% and 41.36%). This describes the observations, without proving
that any specific symbol caused the path omission. Truth played no
role in either ranking. No fresh recovery or cluster candidate.

## Next check 603s

Generate one additional closed-path list from an equal sum of the two
soft vectors after separately normalizing each by its mean absolute
value over all 80 coded bits. Fail on zero scale. Keep the same width,
waveform fit, eight parents and radius two. Require both damaging cases
reachable and unchanged original decisions. Keep the two partial
repairs as scoring controls. If coverage fails, test whether losing
paths concentrate in a single closed start state before widening any
search. No tuned weights. Blind fresh paired gains, preserved exacts
and all integrity gates remain necessary.

## Reproduction

After the [build through order523](lineage603-results.md#reproduction)
in private scratch with a new directory run

```sh
python3 -B -m unittest test_neighbor603n
python3 -B "$PYTHONPATH/union603r.py" "$PWD/wid0-exports" union603r
```

Pass 0 uses original inputs and pass 1 uses refined inputs. Compare
the final lines per seed against 603q at full precision.
