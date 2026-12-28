# I15 · Perfect coded padding can accompany a false end marker

December 28, 2026 · Sindri · P0 · Preliminary Linux x86_64 codec diagnostic. [Frozen plan](padding650-plan.md) · [649](endpoint649-results.md)

**Reject using coded padding to authorize a polarity change.** On both fresh cut decoys the only decoded marker appeared at bit 1424 on the opposite sign. The proposed prefix had 1,423 errors in 1,424 bits. All 144 decoded flush bits, 1,120 combined padding positions and 4,480 individual repetitions nonetheless supported that ending, exactly as on the genuine 178-byte pair. The opposite sign is a diagnostic decode. This experiment makes no delivery claim.

## What changed

Each fresh seed (6500101/2) contributed 14 controls. For the inverted-marker cases, put the bitwise inverse of the four marker bytes at byte 178 and fill all remaining payload bytes with ones. The encoder uses six termination bits for an unmarked whole message. The clipped recording ends before those bits. After startup, a sustained string of ones produces coded ones on both branches. Under opposite polarity they resemble coded zeros.

| Unmarked input, two cases per row | Negative combined / 1,120 | Negative individual / 4,480 |
|---|---:|---:|
| Earlier 6490201/2, 200 bytes | 1,114 | 4,456 |
| Fresh 200 bytes | 1,114 | 4,456 |
| Fresh 269 bytes | 10 | 40 |
| First three complete blocks of 300 bytes | 0 | 0 |

The last row lost the true ending. Ordinary unmarked and ordinary clipped pairs had no marker on either sign. A complete apparent last block does not prove a complete transmission.

True marked 178, 200, 247 and 249-byte messages had 1,120, 768, 16 and 1,424 combined positions respectively, all supporting zero. With 248 bytes no padding exists. Removing one frame from 200 bytes left an apparently correct marker and flush but an incomplete block. Removing the final block from 249 bytes retained the marker without a complete flush. Treat all three boundaries as indeterminate. A whole inversion and five inverted startup probe segments each retained an exact 200-byte marker hypothesis, the latter only on the alternate sign.

## Separate 647 replay

On [24 stored file captures](persist647-results.md), 16 of 20 true marker hypotheses met strict positivity, including the six alternate raw recoveries of accepted inversions. All four noisy true hypotheses contradicted 5–8 of 768 combined positions. Three were native exact successes, two via fallback. A strict veto would sacrifice those three. Relaxing it cannot cure the perfect decoy. Four legacy or clipped controls had no marker.

## Reproduce

GCC 14.2 and Python 3.12.16 from the research checkout. The [reader](padding650.cpp) computes both signs at the same probe SNR and checks stock codec parity. No synthetic zero fill contributes to a positive classification.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/padding650.cpp" -o "$d/test"
python3 -B "$p/test650.py" "$d/test"
```

The [checks](test650.py) require 28 fresh controls and two earlier decoys. Optionally append the saved 647 root to check the 24 retrospective files. Keep raw captures outside Git. Next [651](native651-plan.md) tests the native APIs without changing their decisions.
