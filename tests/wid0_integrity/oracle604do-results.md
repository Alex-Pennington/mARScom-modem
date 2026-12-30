# 604do · No choice between the two words can repair either failure

December 30, 2026 · Sindri · P0 I01 / R04 / R03 · preliminary

**Reject delay selection alone for these two disjoint signals.**
Even an oracle choosing the closer word separately at every call
leaves 18 and 14 wrong bits. Giving the scorer the true magnitude
of the path delay still leaves 18 and 17 errors. One of two changes
in each message substituted a different wrong word.

[Plan](coupled604dn-results.md#next-check-604do) · [diagnostic](oracle604do.py) · [tests](test_oracle604do.py)

| Seed / block | Incoming errors | Native errors | Margin at ±5 samples |
|---|---:|---:|---:|
| 4807680 / 1 | 0 | 13 | −0.068355035 |
| 4906657 / 6 | 16 | 26 | +0.000886558 |
| 4906657 / 8 | 0 | 25 | −0.006559766 |
| 4808480 / 0 | 18 | 19 | −0.003480732 |
| 4808480 / 1 | 0 | 2 | −0.037537007 |
| 4902755 / 3 | 0 | 17 | −0.023617154 |
| 4902755 / 4 | 17 | 14 | −0.017753673 |

| Seed | Stock | Prior rule | Known spacing | Two-word minimum |
|---|---:|---:|---:|---:|
| 4807680 | 13 | 0 | 0 | 0 |
| 4906657 | 51 | 51 | 26 | 16 |
| 4808480 | 21 | 18 | 18 | 18 |
| 4902755 | 31 | 17 | 17 | 14 |

All stock errors localized to these calls. Compare each word's
maximum over both signs. Negative favors incoming. Reconstructed
604dn errors matched the integrated totals. Generated delay and
truth are diagnostic only. These limits apply only to the two fixed
alternatives and unchanged remainder of each selected message.

## Reproduce

Use X and B from [604dk](short604dk-results.md#reproduce), including
its stored controls. The observer extracts new grids for the two
disjoint failures. Match error counts exactly and margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/oracle604do.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_oracle604do)
~~~

## Next check 604dp

Sindri, I01 / R03. Separate missing native proposals from low rank
on 4906657/6, 4808480/0 and 4902755/4 with the four complementary
exact incoming controls above. Audit every native visit including
duplicates, verify the winner, count unique words, rank truth when
present and compare truth against both finalists on the blind grid.
Require exact stock parity. Reject a coverage-only explanation for
each present truth and a two-finalist extension relying on blind
score alone wherever a wrong finalist beats truth. No decoder edits.
