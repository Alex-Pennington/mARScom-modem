# 604dj · Four correct native repairs survive, no extra repair

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

[Plan](blind604di-results.md#next-check-604dj) · [driver](fourth604dj.py) · [tests](test_fourth604dj.py)

**Do not advance.** The blind delay comparison stayed with native
on all seven changed full words. Four were exact native repairs.
Three remained wrong. None of the seven incoming words was exact,
so the challenge cannot demonstrate recovery of a harmful overwrite.
Zero additional repairs, exact losses or changed wrongs. No same-word,
partial or marker calls. The two exact blocks in 4907695 do not
make its full message exact.

| Source / seed | dB | Group | Block | Errors incoming → stock → shadow | Blind margin |
|---|---:|---|---:|---:|---:|
| ARM64 4806038 | −5 | WWW | 2 | 21 → 3 → 3 | +0.008041192 |
| ARM64 4801220 | −3 | EEE | 3 | 19 → 0 → 0 | +0.235802266 |
| ARM64 4802202 | −3 | WWW | 0 | 24 → 17 → 17 | +0.013608675 |
| x86 4903913 | −5 | EEE | 2 | 8 → 0 → 0 | +0.024731471 |
| x86 4909281 | −5 | WWW | 0 | 18 → 18 → 18 | +0.011896339 |
| x86 4907695 | −3 | WWW | 3 | 20 → 0 → 0 | +0.217208427 |
| x86 4907695 | −3 | WWW | 4 | 17 → 0 → 0 | +0.054206598 |

Six disjoint fourth-ranked signals. ARM64 −5 and x86 −3 EEE each
had three entries and were skipped. Local x86_64 builds matched
each other and the checked archive stock fields using source draw
order. No hardware replication, end-to-end change or rate estimate.

## Reproduce

Prepare X and B through [604di](blind604di-results.md#reproduce).
Require identical decisions and margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/fourth604dj.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_fourth604dj)
~~~

## Next check 604dk

Sindri, I01 / R04. Test whether short paths expose a disjoint
overwrite. Exclude ranks one through four in every 604dj cell.
Select one 0.5 ms WWW per source and level and one 2 ms EEE per
available cell by lowest SHA-256 of ASCII 604dk-{seed}. Inventory
before scoring gives 4, 5, 4, 1 short candidates and two long
controls in just ARM64 −3. No short EEE remains. Use spacing only
to stratify. Apply unchanged 604dj scoring, exclusions and gates.
Require at least one additional exact repair, no exact losses or
changed wrongs and archive parity. No substitutions, no 32126442.
