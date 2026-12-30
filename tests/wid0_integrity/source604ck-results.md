# 604ck · Expansion is unnecessary for three-run coverage

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the two 24-word choices.** On 29126417 block 0, three
circular runs can reproduce the correct word from the first 115
unexpanded proposals. No choice of three runs can do so with 114.
The first 154 distinct visits in [604cj](runs604cj-results.md)
contain those 115 originals and 39 additional words. The extra
words are unnecessary for this coverage result.

## Checks and result

[Source audit](source604ck.py) checks the initial ordering, all
eight parents' expansion sequences, deduplicated IDs and every
normalized timing score against the [604ci](predict604ci-results.md)
arrays within 1e−12. Both arms match the table. Positions are in
the packed 40-bit recovery word. All choices below are evaluated
with known truth and supply no decisions to a receiver.

| Sources | Words | Fewest errors with ≤3 runs | Minimum runs for exact |
|---|---:|---:|---:|
| Initial | 1,537 | 0 | 3 |
| Visits absent from the initial list | 6,558 | 5 | 5 |
| First 24 initial | 24 | 7 | 9 |
| First 24 distinct neighborhoods | 24 | 7 | 10 |
| First 154 initial | 154 | 0 | 3 |

The distinct-neighborhood selection scans all visited words in
descending native score order and skips a word within two bit
changes of any retained word. Neither 24-word set contains a
position where all sources are wrong. The limitation is how those
bits group into runs.

An independent enumeration checks all 9,880 triples of boundaries
on the circle. With the first 115 initial words, 24 triples work.
Every successful triple needs rank 115 on at least one arc. For
example, boundaries 5, 16 and 34 take [5,16) from rank 11, [16,34)
from rank 115, and the complementary wrapping arc from rank 7.
These are illustrative reference-selected ranks, unavailable to a
decoder as labels. The native output still has 21 wrong bits.
No preliminary pass, receiver change or submission.

## Reproduce

Use [604ci scratch](predict604ci-results.md#reproduce). The script
builds the unmodified score observer if absent. Require exact counts
above on both arms, no successful triple at 114 and the first
successful example above at 115.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/source604ck.py" "$D"
(cd "$P" && python3 -B -m unittest test_source604ck test_runs604cj test_predict604ci)
~~~

## Next check 604cl

Sindri, I01 / R03. Test whether local evidence can distinguish the
missing span without a larger receiver search. Recover the native
soft input used by the initial visit generator on 29126417 block 0.
Verify the exact encoder, interleaving and sequence score order
against the generator before interpreting ranks. For every circular
18-bit window, rank distinct substrings of the 1,537 proposals by
the soft contributions whose six-bit encoder history and current
bit lie wholly inside that window. Deduplicate identical substrings
and count ties. Compare with global native ordering on the same
substrings. Report the [16,34) example separately from all 40 starts.
Require that example in the top 24 in both arms even with adverse
ties, then test the same rule on exact 30126424 blocks 3 and 4.
These are selected diagnostics. No truth-based choice may enter
delivery. If local scores tie too often, identify the missing
boundary-state evidence before changing the proposal rule.
