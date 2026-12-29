# 817 · Three strict decisions reverse under the file weight

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/169346a5ad320e9c4bbd951d88a34d48497b4f23/SINDRI_STATUS.md)

**The file and stream split does not require tie breaking.** In the
[815 substitution](scale815-results.md) for 8120104 the stream value
strictly wins at all three positions under stream weights. The file
value strictly wins under the swapped weights. These are raw decoder
costs, not probabilities. Both outputs remain wrong.

| Bit | Last input index | Native gap | Swapped gap | Swapped gap with native paths frozen |
|---|---:|---:|---:|---:|
| 667 | 701 | +1 | −1 | −1 |
| 682 | 716 | +1 | −1 | −1 |
| 684 | 718 | +2 | −2 | −1 |

For each zero-based bit, the gap is minimum cost constrained to the
file value minus minimum cost constrained to the stream value. Both
searches start at state zero and allow any final state through the
indicated input. The 17 nonzero contributions changing the gap at
667 and 682 match in both position and value. Their sum is −2. The
two winning constrained paths at each horizon retain their encoded
sequences after the swap. At 684 nine contributions sum to −3 on
the fixed paths. Reoptimizing the two paths changes 11 and 24 coded
positions respectively and moves the gap another unit. This accounts
for the reversal missed by [single changes](single816-results.md).

Use the retained [815 inputs](scale815-results.md#reproduction).

```sh
python3 -B "$p/cost817.py" "$d/815" "$d/813"
```

[Checker](cost817.py) reruns the paired 815 checks, re-encodes each
optimal prefix independently, verifies native decisions and cross-checks
the two minima by scoring the competing sequences in the other schedule.
Expect the exact table, shared contributions true and overlap two.
A strict but small gap on these three bits may not identify a wrong
record. Test that separately on other payloads without changing gates.
