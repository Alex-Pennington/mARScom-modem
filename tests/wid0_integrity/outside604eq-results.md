# 604eq · Excluding both compared words still selects a 20-bit error

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject both decisions.** Requiring all six other fits to agree
retains 4/7 exact words and abstains on the missing-reference
block. Averaging instead retains 6/7 exact words but chooses
20- and 22-bit errors on the two damaged blocks of 4803416.
No production change or independent delivery inference.

[Plan](challenge604ep-results.md#next-check-604eq) ·
[analysis](outside604eq.py) · [tests](test_outside604eq.py)

For each pair of the top eight, exclude both from training. Sum
the two taps equally and require a margin above 1e−9 against
each opponent. Each table margin is the weakest comparison for
the original leader. Dissent gives training ranks that fail to
favor the leader against its worst single-fit opponent.

| Signal / block | Unanimous margin | Mean margin | Worst opponent rank | Dissenting ranks |
|---|---:|---:|---:|---|
| 4803416 / 2 | −655.898686 | −289.680340 | 3 | 5, 6, 7, 8 |
| 4803416 / 6 | −574.038726 | −244.681133 | 5 | 3, 6, 7, 8 |
| 4903364 / 1 | 1553.026970 | 1959.442980 | — | none |
| 4905631 / 1 | 2978.219720 | 3130.736759 | — | none |
| 4905631 / 5 | 1213.282325 | 1453.487864 | — | none |
| 4801523 / 1 | −99.376715 | 20.710664 | 2 | 5, 7, 8 |
| 4801523 / 2 | −339.919281 | 107.837387 | 6 | 2 |
| 4801523 / 4 | 2185.909552 | 2476.802509 | — | none |

The mean picks ranks 2 and 8 on 4803416. All other mean
winners are exact. The two rules share observations and the
eight-word selection. Stop fitting confirmation rules to these
lists. The block 6 reference is still unavailable to selection.

## Reproduce

Use B from [604ep](challenge604ep-results.md#reproduce). Require
counts and identities exactly, margins within 1e−6. Two tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/outside604eq.py" "$B"
(cd "$P" && python3 -B -m unittest test_outside604eq)
~~~

## Next check 604er

Sindri, P0 I01 / R03. Localize 4803416 by a paired noise intervention
on the original synthetic signal. Replay the same draw at −5 dB.
Before the audio filter, scale only the added noise to the +8 dB
level in each combination of three regions (nominal block 2, block
6 and the rest). Hold propagation, payload and sampling fixed.
Require uniform endpoints to match the unmodified generator and
verify prefilter partitioning. Record actual per-block stock errors,
acquisition, ID and EOM. Test whether changing each block alone
restores that word without damaging any correct word, and whether
both together suffice. No algorithm change, controls from the
same signal only. Keep 32126442 sealed.
