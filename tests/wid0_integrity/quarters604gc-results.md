# 604gc · Four comparisons rule out a common weighting of ten-symbol groups

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](window604gb-results.md#next-check-604gc) · [Analysis](quarters604gc.py)
· [Tests](test_quarters604gc.py)

**Reject every fixed nonnegative weighting of these four groups
under the stated preservation rule.** Neither frame can rank the
absent word on 4801966 ahead of all its rivals while keeping all
previously positive pairwise margins. This applies even when the
weights may differ between frames. It does not exclude changing
the gain model, adapting weights to observations, or preserving
only complete messages instead of every positive word comparison.

## Checkable contradiction

Each row gives four full-gain score differences, truth minus one
rival, summed within symbols 0–9, 10–19, 20–29 and 30–39. A common
weight vector must give every required row a strictly positive
weighted sum. The 559 required pairs include all 47 on 4801966
and 512 previous wins elsewhere. The other two union pairs were
already losses. Adding them cannot restore feasibility.

| Frame | Seed | Index | Wrong bits | Positive multiplier | 0–9 | 10–19 | 20–29 | 30–39 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Native | 4808152 | 19 | 25 | 86,823 | −297.82 | 670.67 | −503.92 | 374.08 |
| Native | 4808152 | 45 | 20 | 341,478 | 196.39 | 440.35 | −197.66 | −196.84 |
| Native | 4801966 | 34 | 17 | 437,516 | 52.05 | −804.94 | 16.33 | 156.68 |
| Native | 4904735 | 41 | 8 | 134,182 | −636.70 | 910.11 | 615.95 | −411.88 |
| Flat | 4808152 | 19 | 25 | 188,909 | −352.02 | 651.28 | −495.67 | 319.78 |
| Flat | 4808152 | 45 | 20 | 202,184 | 178.86 | 433.79 | −218.47 | −220.35 |
| Flat | 4801966 | 10 | 29 | 585,798 | 5.50 | −469.53 | 141.21 | −83.23 |
| Flat | 4904735 | 41 | 8 | 23,109 | −630.89 | 978.59 | 579.32 | −380.71 |

Index is zero-based within sorted distinct union words after
excluding truth. Multiply the rows within each frame by the
positive multipliers, sum and divide by their sum. Using full
precision the native result is (−21.4542, −21.4552, −21.4547,
−21.4546) and flat is (−41.6966, −41.6973, −41.6966, −41.6970).
Every entry is negative. No nonnegative vector summing to one
can give this combination a positive score, which contradicts
the requirement. Only three selected signals supply this
counterexample. This is a feasibility check, with no estimate
of the frequency of failure.

## Reproduce

With [604fy setup](frames604fy-results.md#reproduction) and
SciPy 1.17.0, run the following in tests/wid0_integrity. The
same optional export check applies. This run reused the ten
stored observations. All 27 targeted tests passed.

~~~sh
python3 -B -m unittest test_quarters604gc test_window604gb test_witness604ga test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B quarters604gc.py
~~~

The solver suggests witnesses only. The code separately verifies
the listed integer multipliers using exact fractions of the
computed binary floating-point margins. Require all four results
below −21 native and −41 flat. Other valid witnesses may exist.

## Next check 604gd

Sindri · P0 I01 / R03. Return to the missing proposal on 4801966.
Use the same ten stored inputs to replay the stock second pass
offline from exact training, each single-bit training change,
and the closest available first-pass label (lexical tie break).
Check the same reference word in both frames. Verify each replay
against four evenly spaced original option triples per input and
the nearest label before interpreting it. Test whether exact
training is sufficient and how often one change loses the word.
Require all controls to match. Diagnostic reference use only.
