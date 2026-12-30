# 604cq · No top-64 start works even without beam pruning

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject a wider beam at this depth from the leading proposals.**
Only six of 42 distance-eligible initial words per arm admit any
strictly improving route to truth. At least 383 distinct words beat
each of those six at every timing offset. The [604cp](beam604cp-results.md)
nearest-start success does not generalize to a native shortlist.

## Exact search bound

[Post-decision observer](bound604cq.py) checks native output parity,
reuses previously scored words and verifies repeated scores exactly.
Inputs are the same four selected signals at −3 dB. Keep native
scoring, arbitrary beam width, one or two flipped bits per move
and at most five moves. Do not change proposals or decoder outputs.

At depth j a feasible word must be within 2j flips of the start
and 2(5−j) of truth. Each bit differing from both endpoints where
the endpoints agree costs two flips. With seven to ten initial
errors there can be at most one such bit at a time. Enumerate
every subset of remaining original errors and zero or one outside
bit, intersect the two distance bounds, then propagate all strictly
improving edges. This also permits reintroducing previously corrected
errors. Separately track paths that never introduce an error. The
only five-error start has no improving first move among its 820
neighbors in [604co](moves604co-results.md). No other start has
fewer than seven errors. Tests compare layers and both path lengths
against full small binary spaces.

| Seed / block | Eligible per arm | Feasible initial ranks | Shortest moves |
|---|---:|---|---|
| 29126412 / 3 | 7 | 977 | 5 |
| 29126415 / 0 | 17 | None | — |
| 29126415 / 4 | 6 | 1262 | 5 |
| 29126416 / 2 | 3 | None | — |
| 29126417 / 0 | 9 | 687 (arm 1 uses 686), 1095, 1171, 1269 | 4, 5, 4, 5 |

Only rank 1095 requires a detour. The first feasible rank in each
block is unchanged when detours are allowed. Reaching truth does
not mean it would be selected. For instance 29126415/4 already
has a stronger rival in [604cn](parent604cn-results.md).

## Can the timing combination recover these starts?

[Dominance check](dominance604cq.py) compares distinct initial words,
excluding duplicate refinements. For each feasible start, count
competitors beating it by more than 1e−10 at all three offsets.

| Seed / block | Start rank, arm 0 | Stronger, arm 0 / arm 1 |
|---|---:|---:|
| 29126412 / 3 | 977 | 383 / 383 |
| 29126415 / 4 | 1262 | 1,072 / 1,072 |
| 29126417 / 0 | 687 | 436 / 436 |
| 29126417 / 0 | 1095 | 1,065 / 1,064 |
| 29126417 / 0 | 1171 | 911 / 910 |
| 29126417 / 0 | 1269 | 1,173 / 1,172 |

Any common ranking function that strictly prefers a word when
all three components improve must therefore rank every viable
start 384th or worse. This includes nonnegative weighted sums
with positive total weight, maximum and minimum. This restriction
applies to start selection with unchanged native moves. It does
not cover changing the score used for transitions, longer paths,
independent observations or new proposals. The reference was used
only to establish a bound. No new panel, candidate or gain.

## Reproduce

Use [604co scratch](moves604co-results.md#reproduce). Expect the
exact tables above. The diagnostic evaluates 14,489, 3,060, 21,914,
2,757 and 1,466 unique words per arm for 29126417/0, 29126412/3,
29126415/0, 29126415/4 and 29126416/2 respectively.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/bound604cq.py" "$D"
python3 -B "$P/dominance604cq.py" "$D"
(cd "$P" && python3 -B -m unittest test_bound604cq test_beam604cp)
~~~

## Next check 604cr

Sindri, I01 / R03. On the same 1,537 initial entries use the
alternative scoring formulas from 604ao and 604bv to rank starts
by coherent four-way scores and projected bit scores with first
and refined training labels. Recheck the recorded soft vectors
and truth alignment. Evaluate each ordering on the distinct
initial words. Require at least one feasible top-64 start on both
29126412/3 and 29126417/0 in both arms before testing such a
shortlist. Keep 29126415/4 separate. If no ordering qualifies,
count joint dominance with the three native scores. No fitting.
