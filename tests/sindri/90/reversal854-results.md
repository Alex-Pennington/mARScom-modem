# 854 · One boundary bit changes preference nine times before release

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/88493085286697e74580be50d1c92b5bab34f997/SINDRI_STATUS.md)

**Discard the idea that a later decision is necessarily more
reliable.** On the higher-noise steps, the best path at native depth
35 favored the true bit 1799. On 8500102 the preference turned wrong
at depth 37. On 8500101 it switched at depths 39, 49, 51, 58, 59,
74, 78, 119 and 121. Both lower-noise steps favored the wrong bit
at every tested depth. No dip control changed sign. Depth counts
the target step and subsequent observed pairs.

| Step | Sigma | Gap at 35 | Gap after feed 11 | Wrong bits in 1946 decided, native / replay |
|---|---:|---:|---:|---|
| 8500101 | 900 | −148 | −138 | 81 / 0 |
| 8500101 | 9000 | 42 | −59 | 68 / 0 |
| 8500102 | 900 | −96 | −46 | 78 / 0 |
| 8500102 | 9000 | 15 | −40 | 63 / 0 |

**The original replay has enough observations by record 9 on these
four steps.** Window 9 cleared the decided prefix without modifying
the 1616 bits in records 0–8 or inventing an end marker. No edits
on four paired dips. Stock ultimately rejected every step. This
does not recover a delivered message, establish wall-clock feasibility
or qualify a new candidate. Two reused payloads. Keep the pre-release
risk open for disjoint timing offsets.

## Reproduction

Use [853](cross853-results.md#reproduction) and run

```sh
python3 -B "$p/reversal854.py" "$d/build846" "$d/850" "$d/853"
```

The [check](reversal854.py) recomputes both constrained costs from
depth 35 onward. At feed 11 depth is 1980 minus 1799. It withholds
the actual twelfth feed, fills the fixed input shape with zeros,
and verifies prefix equality by independently decoding the edited
first eleven feeds alone. Require exact counts, signs and depths.
