# 1015 · All 96 cheaper paths differ before the pinned interval

December 29 · Sindri · P0 I22-P · Preliminary, cached playback only

With bits 657–677 held correct on noisy 10030101, **19** cheaper paths
differ only before that interval and **77** differ on both sides.
All four additional ties also differ on both sides. No later-only
rival reaches truth. Every one of these 100 alternatives differs at
bit 655. On noisy 10030102 the remaining rival is later only.

| Input | Earlier only, strict / tied | Both sides, strict / tied | Later only, strict / tied | Truth rank | Rank with correct entry at 657 |
|---|---:|---:|---:|---:|---:|
| 10030101 noise | 19 / 0 | 77 / 4 | 0 / 0 | 97–101 | 1 |
| 10030102 noise | 0 / 0 | 0 / 0 | 1 / 0 | 2 | 2 |
| Both intact, each | 0 / 0 | 0 / 0 | 0 / 0 | 1 | 1 |

With only bit 656 added to the [1014 constraint](short1014-results.md),
rank stays 97–101. Adding 655 alone to the center moves it to first.
But pinning 655 without the center leaves 47,840 cheaper paths and
truth ranks 47,841–49,073. The other noisy control ranks second in
all three tests. Reject a single-bit explanation or a universal entry
correction. This diagnostic assumes known payload bits and correct
block boundary states. It grants no recovery or verification credit.

## Reproduce

Use the [1003 cache](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/split1015.py "$FRESH"
```

The [driver](split1015.py) subtracts one-sided histograms from all
nonpositive-cost rivals after removing truth. Each path is counted
once. It checks the partition against exhaustive small cases including
ties, the independent right subwindow, and both closed subwindows with
the six preceding bits pinned. Require exact counts and ranks above.
Next locate the later-only 10030102 rival and measure whether its
cost advantage survives independent changes to the tail observations.
