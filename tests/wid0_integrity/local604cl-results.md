# 604cl · Interior evidence misses the required segment

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject interior scoring alone.** On 29126417 block 0 the correct
18-bit substring at [16,34) rises from rank 70 to 54 of 394 distinct
strings. It misses the [frozen top 24](source604ck-results.md#next-check-604cl)
in both arms. None of the other 39 starts passes either. The original
rank 115 counted whole words, including repeated substrings.

## Verification

[Observer](local604cl.py) compares waveform hashes and decoded fields to
604ab and captures the original observations used for recovery, before
decision-directed refinement. It verifies the interleaver increment 11,
the exact deinterleaved inputs, six-bit start state (newest bit low),
and all 64 × 24 tail-biting path metrics in generator order, including
descending order within each state. The separate refined entry makes
1,537 entries. The re-encoded interleaved symbol calculation agrees
within 1e−10 absolute plus 1e−12 relative. Sequential sums match exactly.

[Rank comparison](spans604cl.py) uses each distinct substring once,
at its first appearance in descending native recovery order. Local
scoring uses the 12 encoder steps whose seven inputs fall entirely
inside that substring. Equal scores count against truth. No present
target tied with another string. All 40 starts overlap. The two
arms share each signal and give identical counts below.

| Seed / block | Absent | Global top 24 | Interior top 24 | Better / same / worse when present |
|---|---:|---:|---:|---:|
| 29126417 / 0 | 26 | 0 | 0 | 9 / 0 / 5 |
| 30126424 / 3 exact | 0 | 40 | 9 | 0 / 0 / 40 |
| 30126424 / 4 exact | 0 | 40 | 31 | 0 / 5 / 35 |
| 30126424 / 8 wrong | 0 | 1 | 7 | 9 / 1 / 30 |

## Boundary check after rejection

[Boundary diagnostic](edges604cl.py) fixes surrounding bits and adds
the six affected outputs on each side to the interior score, separately
and together. Correct surroundings use known answers only after
decoding. The last column instead takes both sides from the highest
ranked initial native word. Entries are target ranks at start 16.

| Seed / block | Interior | Correct left | Correct right | Both correct | Native leader sides |
|---|---:|---:|---:|---:|---:|
| 29126417 / 0 | 54 | 34 | 11 | 6 | 192 |
| 30126424 / 3 | 409 | 133 | 28 | 7 | 7 |
| 30126424 / 4 | 23 | 1 | 1 | 1 | 1 |
| 30126424 / 8 | 14 | 1 | 16 | 1 | 143 |

With both correct sides all 14 present targets on 29126417 reach
the top 24, none first. With the native leader none reach the top
24. Even correct sides cannot supply the 26 absent substrings.
This is a conditional ranking result on two selected signals.
No scoring change went into a receiver.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16 and NumPy 2.3.5.
Keep the scratch arrays outside Git. Require exact ranks and counts.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/kit604ab.py" "$D/baseline"
python3 -B "$P/local604cl.py" "$D"
python3 -B "$P/spans604cl.py" "$D"
python3 -B "$P/edges604cl.py" "$D"
(cd "$P" && python3 -B -m unittest test_local604cl)
~~~

## Next check 604cm

Sindri, I01 / R03. On the saved arrays take the six preceding and
six following bits from each of the first 24 native words. Compare
same-word flanks with independent left and right choices. Count
correct flanks and attainable ranks before evaluating an unlabelled
rule. Average the signed contributions over the 24 choices on each
side and check the top 24 at [16,34) and all 40 starts, with both
exact controls. Require the example to enter the top 24 in both
arms and all 80 control substrings retained. If that fails, bound
the range of ranks over all 576 pairs and identify which side
limits coverage. Do not select flanks from known truth for delivery.
