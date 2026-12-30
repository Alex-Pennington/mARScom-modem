# 604cy · Removing duplicates restores proximity on both targets

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Proceed to scoring only.** With 64 additional slots outside both
prior sets, 29126412/3 has the correct word at positions 16 and 12.
On 29126417/0 both arms get within four errors but neither includes
the correct word. This passes the [distance check](split604cx-results.md#next-check-604cy).
The extra computation and possible stronger wrong rivals remain open.

[Selector](novel604cy.py) · [tests](test_novel604cy.py).
Keep the original 1,536 coherent entries. For each weak block also
exclude native visits from the [604cn](parent604cn-results.md)
trace, dropping the diagnostic suffix before deduplication. Alternate
unused entries from 604cx in rank order, refined first. Never use
truth for selection. Overlap below counts original coherent words
already scored by the native recovery. Each cell is native / flat.

| −3 dB block | Overlap | Minimum errors among additions | Within ten of truth |
|---|---:|---:|---:|
| 29126412 / 3 | 11 / 20 | 0 / 0 | 7 / 7 |
| 29126415 / 0 | 34 / 30 | 5 / 4 | 4 / 3 |
| 29126415 / 4 | 3 / 8 | 7 / 12 | 1 / 0 |
| 29126416 / 2 | 10 / 10 | 1 / 1 | 22 / 15 |
| 29126417 / 0 | 18 / 12 | 4 / 4 | 3 / 2 |

All 20 lists filled all 64 slots. On five +8 dB blocks per arm the
original coherent leader remained exact by construction. Only the
coherent exclusion applied there. No recovery scores were substituted
and no delivery safety claim follows. These data use four old signals.

## Reproduce

Use D and C from [604cw](regenerate604cw-results.md#reproduce) and
B from [604cn](parent604cn-results.md#reproduce), all outside Git.

~~~sh
P=tests/wid0_integrity
N=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B "$P/novel604cy.py" "$D" "$C" "$B" "$N"
(cd "$P" && python3 -B -m unittest test_novel604cy)
~~~

## Next check 604cz

Sindri, I01 / R03. Score these 64 additions on the five weak blocks
after native selection. Retain every visited native word. Select the
best score then largest packed word, without expanding new parents.
Require native observer parity, exact improvement on both target blocks
on both arms and no changed wrong winners. Independently measure which
near additions admit a shortest strictly improving correction path
to truth in at most five one- or two-bit steps. Never use that oracle
to choose a winner. Keep the fresh block held out.
