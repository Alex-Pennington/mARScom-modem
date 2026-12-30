# 604fj · One extra finger at the first symbol can flip 25 bits

December 30 · Sindri · P0 I01 / R03 · preliminary injected diagnostic

[Plan](paths604fi-results.md#next-check-604fj) · [Probe](choices604fj.py)
· [Tests](test_choices604fj.py)

**On 4805682 A, adding either the −3 or the −1 finger to
first-pass energy at word 2 symbol 0 reproduces the entire 25-bit
wrong pattern at bit 296.** The other 256 payload bits remain
correct. No native receiver changed. All paths here are zero-based
symbol positions and chip offsets relative to the center.

## Individual changes

[604fi](paths604fi-results.md) isolated two symbol positions.
They contain four distinct finger changes. The first check
incorrectly assumed one per position. The probe now enumerates
their full power set. Hold coherent combining and rescoring
selections native. Compare every trial's actual returned bytes
with the released wire-order words, the injected power swap,
the truth and the receiver's own baseline. Check acquisition,
tracking, quality, previous and subsequent traces, EOM and
the untouched flat arm.

| Additions to A | Subset code | Errors first → final | Same payload as power swap |
|---|---:|---:|---|
| None | 0 | 9 → 0 | No |
| Symbol 0, −3 | 1 | 25 → 25 | Yes |
| Symbol 0, −1 | 2 | 25 → 25 | Yes |
| Symbol 0, +1 | 4 | 11 → 17 | No |
| Symbol 22, −1 | 8 | 11 → 17 | No |
| Symbol 0, −1 and +1 | 6 | 6 → 0 | No |
| All except symbol 0, −3 | 14 | 6 → 0 | No |
| All four | 15 | 25 → 25 | Yes |

Ten subsets reproduce the identical 25-bit pattern, three deliver
17 wrong bits and three are exact. Removing −3 from the full set
restores exact delivery. It is sufficient alone and unnecessary
when −1 at symbol 0 acts alone. The effect is nonmonotonic.

The reverse history A+B has five removals. Only subsets 3 and 19
yield a wrong delivery, each with 25 errors. Both remove −3 and
−1 at symbol 0, with or without removing +1 at symbol 4. Equal
counts do not establish equal error locations across directions.
Separate 4902120 stays exact at 352 bits for all 8 forward and
32 reverse subsets. These combinations on two selected inputs
are dependent, with different available changes on the control.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity require exact counts and payload matches.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B choices604fj.py
python3 -B -m unittest test_choices604fj
~~~

## Next check 604fk

Sindri · P0 I01 / R03. On the unmodified source inputs for
4805682, 4902120 and the four [604fj clock cases](rates604fj-results.md),
verify the original stock outputs. Test whether −3 or −1 actually
enters energy at symbol 0 of word 2. Remove each if present and
both together, holding all other choices fixed. Check the full
payload, EOM, the damaged word, unaffected words and exact controls.
Reject as an explanation of native damage if never selected or
if removal leaves all wrong decisions intact. No release changes.
