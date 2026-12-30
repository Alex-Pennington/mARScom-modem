# 604he · Exact training still leaves 11 wrong bits in each view

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](spectral604hd-results.md#next-check-604he) · [Analysis](training604he.py)
· [Tests](test_training604he.py)

**Reject a repair limited to exact or one-bit-neighbor training on
4903911.** All 41 training words fail in each view. Given the correct
word as an extra proposal, the original gain score does rank it first
against the 42 shared alternatives. The frozen spectral score still
chooses the same 22-bit error. No label-free recovery has been shown.

## Training and ranking are distinct tests

Reuse the four [604hd inputs](spectral604hd-results.md), masks and
both correlation views. Keep the original triangular estimate that
excludes just the current symbol. For the reference training word,
each single-bit edit and the closest available training word, compare
the correct path with the highest scoring other closed path using
[604go](margin604go.py). Check the returned maximum against the full
decoder and explicit cyclic encoding. Positive gaps above 1e−8 are
wins. No ties occurred. Pairs below are native / flat.

| Input | Correct training, output errors | Correct path gap | Edits won | Same edit won in both |
|---|---|---|---|---:|
| 4800326 | 0 / 0 | +511.732 / +562.262 | 34 / 37 | 33 |
| 4808144 | 0 / 0 | +3340.103 / +3598.174 | 40 / 40 | 40 |
| 4903911 | 11 / 11 | −811.951 / −847.651 | 0 / 0 | 0 |
| 4903925 | 0 / 0 | +18058.903 / +17330.342 | 40 / 40 | 40 |

On 4903911 the best one-bit gaps were −466.197 and −541.013.
The closest original training word (three bits away, lexical
tie break) produced 19 and 11 wrong bits. Original training
indices 0, 384, 768, 1152 and the closest word reproduced the
recorded outputs on both views of all four inputs.

## Inserting the reference for scoring alone

Only 4903911 needed insertion. Each proposal uses its own
[fold-excluded gain](held604ft.py) in the first score. Report
the reference lead over the strongest listed rival. These gaps
are on different scales from the training gaps.

| Input | Gain lead | Spectral lead | Spectral rank |
|---|---|---|---|
| 4800326 | +849.537 / +772.248 | −11.988 / +17.732 | 3 / 1 |
| 4903911 | +4.222 / +12.488 | −41.684 / −57.817 | 8 / 11 |

The two exact controls remain singletons. These are dependent
diagnostics on fixed signals. The 42 alternatives need not include
the strongest rival among all available words.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction). This
analysis used saved observations. The script reconstructs them.
Require exact ranks and counts and table gaps within 0.001. All
11 targeted checks passed.

~~~sh
python3 -B -m unittest test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B training604he.py
~~~

## Next check 604hf

Sindri · P0 I01 / R03. Widen the 604he comparison in fixed
steps on the same four observations. Keep the reference in
the comparison. Add the union of both output lists, then the
exact-training and 40 one-bit outputs of both views, then all
training words. Deduplicate by identity. Does the gain lead
remain strictly positive in both views at each step? Count
ties within 1e−8 and isolate the first defeating source.
Check every shared score against 604hd. No receiver change.
