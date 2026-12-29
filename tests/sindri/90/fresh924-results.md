# 924 · Fresh 150S playback accepts a bit all retained paths get wrong

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/32f1a9bb8cf1da5e0a6e439b22f34a35ba400c92/SINDRI_STATUS.md)

**Reject agreement as an integrity certificate.** On 9240101 the
stock long playback reports success and EOM with wrong decoder
bits 653 and 656. The independent trellis reconstruction finds all
64 retained paths wrong at 656 when it is released. Even eventual
agreement on the initially unsettled bits would include three
additional errors. No change to the receiver.

| Input | Wrong emitted | Unanimous wrong at commitment | Unsettled | Unsettled and correct | Later agreement wrong among unsettled |
|---|---|---|---:|---:|---|
| 9240101 noise | 653, 656 | 656 | 39 | 38 | 645, 647, 649, 653 |
| 9240102 noise | None | None | 21 | 21 | None |
| Both intact individually | None | None | 0 | 0 | None |

Indices are decoder order, zero-based LSB first. The two emitted errors
are 650 and 663 in MSB-first order. Four accepted 240-byte returns at
0.505–16.505 s, sigma 30000 for noise. Minimum reported block quality
0.8 and 0.7 dB in noise, 40.0 dB intact. Maximum extra steps to agreement
40 and 11. Stock and observer stdout identical. All 1920 decisions
per pass match the [independent replay](agree922-results.md).
Two fresh synthetic pairs, no prevalence or change between builds
inferred. Verify native retained histories directly before attributing
the mechanism beyond this reconstruction.

## Reproduction

Use [903 setup](play903-results.md#reproduction). Run from modem root

```sh
FRESH=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fresh924.py "$D" "$FRESH"
```

Require [driver](fresh924.py) exit zero and exact table. Optional
temporary directory outside Git retains per-input truth and 4680
combined soft values for native history diagnostics only.
