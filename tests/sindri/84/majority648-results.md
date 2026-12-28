# I15 · Two correct-looking sign checks can agree on the wrong prefix

December 28, 2026 · Sindri · Preliminary codec diagnostic · Linux x86_64 · [Frozen plan](majority648-plan.md) · [647](persist647-results.md)

**Reject automatic rotation based on majority, frame signs or FEC disagreement.** On two fresh crossed controls, both a 160/281 probe majority and the lower FEC mismatch count (2 versus 4) favored inverting the data. Keeping the native sign was exact. Changing it got all 686 decided bits wrong on both seeds. This is a constructed counterexample after equalization. It does not show an accepted receiver regression or a field rate.

## Frozen test

Each of two disjoint payloads contributes 18 first blocks. Viterbi output stops before flush. All comparisons hold demapping SNR at +2 dB.

| Perturbation | Cases | Exact native / opposite sign | Exact after local frame signs |
|---|---:|---:|---:|
| Clean or entirely reversed | 4 | 4 / 0 | 4 |
| 24 whole frames | 4 | 4 / 0 | 4 |
| 136–160 whole frames | 24 | 0 / 0 | 24 |
| Data only, 160 frames | 2 | 0 / 0 | 0 |
| Probes only, 160 frames | 2 | 2 / 0 | 0 |

In the 24 long mixed cases neither global sign recovered a prefix. Seed 6480101 had 335–379 bit errors across the two signs, seed 6480102 had 322–365. Repetition combining canceled 854–983 of 1,372 coded positions compared with only four zeros in the 24-frame cases. The FEC mismatch counts tied once among the long cases. Even a strict preference cannot show a solution exists. The majority sacrificed both probe-only exacts. Local signs repaired all 24 matched disturbances but introduced 344 and 346 errors on the probe-only pair.

## Why the FEC preference can reverse

On the ten frozen examples with one exact offset, fewer re-encoding disagreements always favored it. In separate retrospective checks on 22 saved first stream blocks each from 646 and 647 the lower count and majority also picked the exact prefix in every case. The gap was always six counts. This excludes the two 647 file fallbacks and says nothing about full messages.

The [encoder](../../../third_party/m110-modem/src/modem/viterbi.h) starts at zero. Encoding all ones locates the six coded positions where complementing every input bit does not negate the symbol. They occur in the first six encoder steps and map to 24 transmitted data symbols after repetition. The diagnostic independently checks the mask against two actual complementary encodings.

In 48 secondary trials (6480201/2), flip or erase all four copies of the first one through six such positions. With three positions flipped the two offsets tied 3–3. Four through six flips preferred the wrong offset on both seeds despite an exact native prefix. Erasing all six tied 0–0. Shifting the same masks by 200 coded positions retained the native preference even when six flips left one bit wrong per seed. The count measures code consistency, not payload integrity.

The eight additional cases (6480301/2) cross four startup flips with 160 inverted probe frames. Neither factor alone drew both votes to the wrong sign. Together they did on both payloads. These are deliberate sensitivity tests, without a propagation model.

## Reproduce

From the research checkout with GCC 14.2 and Python 3.12.16, run the [diagnostic](majority648.cpp) and [checks](test648.py).

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/majority648.cpp" -o "$d/test"
python3 -B "$p/test648.py" "$d/test"
```

Expect 36 frozen, 48 startup and 8 crossed cases. For optional retrospective checks append the existing 646 and 647 capture roots as separate arguments. To inspect individual rows run the binary alone, with --startup or with --cross. After the four case fields come the native offset, opposed count and three triples (native, opposite, local). Each triple contains bit errors, FEC disagreements and zero weights.

**Next I15 649** · [Test end-marker evidence on both signs](endpoint649-plan.md). Keep all gates and production settings unchanged.
