# 604dq · The union mask supplies all seven correct words

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Pass list coverage only.** Using the union of the observed finger
positions across the block puts the exact word in all seven 1,536-word
lists. The refined training list still misses 4902755/4. None of the
three previously missing words lies within two edits of a top-eight
parent in any list. The changed proposal source matters more here
than expanding the same eight parents.

[Plan](visits604dp-results.md#next-check-604dq) · [observer](reach604dq.py)
· [tests](test_reach604dq.py). Each distance pair is the minimum number
of wrong bits over all starts / the top eight by native fit. The native
list includes the refined word, for 1,537 entries. The two alternate
lists use width 24 in each of 64 states. Rank pairs give the one-based
soft source rank / rank after native fit. Keep all starts before
expanding neighbors. Lower is better.

| Seed / block | Native | Refined | Union | Refined ranks | Union ranks |
|---|---:|---:|---:|---:|---:|
| 4808480 / 0 | 3 / 18 | 0 / 16 | 0 / 18 | 1 / 214 | 7 / 182 |
| 4902755 / 4 | 2 / 11 | 4 / 16 | 0 / 13 | absent | 173 / 14 |
| 4906657 / 6 | 5 / 15 | 0 / 14 | 0 / 16 | 45 / 124 | 2 / 94 |
| 4807680 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 2 | 1 / 2 |
| 4808480 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 3 | 1 / 2 |
| 4902755 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 8 | 1 / 8 |
| 4906657 / 8 | 0 / 18 | 0 / 6 | 0 / 0 | 1 / 11 | 5 / 7 |

At 4902755/4 the first native start within two errors ranks 298.
Neither soft nor fit ordering puts all seven union targets first.
All stock archive checks, waveform and paired local record comparisons
passed. Seven selected calls on four prior signals, local x86_64.
No independent validation, throughput result or delivery change.

## Reproduce

Use the archive and environment in [604de](archive604de-results.md#reproduce).
Set X to the absolute extracted directory and B to a fresh temporary
directory outside Git. Reuse these observers if already built.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
PYTHONPATH="$P" python3 -B -c 'from bound604cq import build, observer, Path, sys
build(Path(sys.argv[1]), observer)' "$B/score604cz"
PYTHONPATH="$P" python3 -B -c 'from archive604de import build, observe, Path, sys
build(Path(sys.argv[1]), observe)' "$B/archive604de"
python3 -B "$P/reach604dq.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_reach604dq)
~~~

Require the exact distances and ranks. Keep scratch arrays outside Git.

## Next check 604dr

Sindri, I01 / R03. Freeze each union list plus the incoming and native
winner. Estimate delay magnitude from the incoming word's 48 signed
lags using the 604di constant guard. At that one magnitude, maximize
over both signs independently for every proposal. No generated delay,
truth or truncation in selection. Require both 4808480/0 and 4902755/4
and all four exact controls ranked first. Grade 4906657/6 separately.
For failures compare the ranks of the correct word and the two finalists.
This is an observer only. No grant of delivery from list coverage.
