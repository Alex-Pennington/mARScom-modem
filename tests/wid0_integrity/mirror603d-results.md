# WID 0 · Two fresh wrong deliveries at a correct endpoint

December 29 · Sindri · P0 I01 / I03 · Preliminary native diagnostic

**Keep factor 2 and all integrity checks.** Two new seeds produced two
different wrong payloads at EOM bit 240. A signed delay intervention
explains one damaged word offline. It leaves a separate final overwrite
untested. No deployable candidate or change to native behavior.

## Frozen paired test

[Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/b6a49b595d39e9e184fa5c099e3bf24040628722/tests/wid0_integrity/train603c-results.md#frozen-follow-up-603d)
and [driver](mirror603d.py). Compare the native second pass at word index 1
with the same correlations, timing and training while including one extra
RAKE offset throughout the word. Offsets are chips. A zero means no
wrong bits in that word. Delivery is the untouched modem's full result.

| Seed | Fourier delay | Native first → refined → final stage | −1 | +1 | −2 | +2 | Native delivery |
|---|---|---:|---:|---:|---:|---:|---|
| 29120103 | unmoved | 0 → 0 → 0 | 0 | 0 | 0 | 0 | exact |
| 29120103 | negative | 20 → 19 → 19 | 3 | 27 | 20 | 23 | no EOM |
| 29120103 | positive | 0 → 0 → 0 | 0 | 0 | 0 | 0 | 5 wrong in word 2 |
| 29120104 | unmoved | 0 → 0 → 0 | 0 | 0 | 0 | 0 | exact |
| 29120104 | negative | 17 → 15 → 15 | 0 | 23 | 15 | 15 | 15 wrong in word 1 |
| 29120104 | positive | 0 → 0 → 0 | 0 | 0 | 0 | 0 | exact |

Both unmoved controls were exact. Across four signed perturbations relative
to their matched unmoved signals, there were three exact losses, two
new wrongs and one missing delivery. The two signs share payload and noise
per seed. These are stress cases, with only two independent seeds.
Instrumented and untouched stdout matched on all six. No extra deliveries
arose from observation. Same native build and fixture as [603c](train603c.py).

The directional test meets its narrow negative-side criterion. The
matching offset restores one wrong refined word where its mirror does
not. It leaves 3 versus 27 errors on the stopped word. There are no
exact word losses on either side. Positive ramps offer no wrong word 1
to test. This cannot establish symmetry or a blind selection rule.
The +2 result on 29120102 does not generalize to 29120104.

## What happened on 29120103

Word indices and bit positions start at zero. Trace follow-ups on the
same two inputs add no trials. On the negative ramp word 1 has mean
correlation 0.231919, below 0.25. First and refined words disagree.
The [weak-block stop](../../third_party/m110-modem/src/m110d/appd_walsh.h)
fires after one decoded block. The 19 errors describe a provisional
word only. Keep this stop.

On the positive ramp the native recovery search leaves exact word 1
unchanged. On word 2 it changes **20 → 0 → 5** errors, with wrong bits
80, 109, 111, 113 and 117 in the delivered payload. All remaining words
are exact. Mean correlation is 0.297851, the alternate family wins and
measured delay is 10 samples. The selected word is absent from the 1,537
ranked entries and comes from local expansion of the top eight.
Its full score beats the exact word 0.104359 to 0.103812. Even the
[603 split score](recovery603-results.md) favors the wrong word
−0.036976 to −0.055567 at alignment −1. Both scores are negative.
A relative split-score comparison alone cannot protect this word.
The full search already saw the observations, so this split is diagnostic.

**Next.** Compare the first point where the exact word loses to the
ranked list versus local expansion on this positive case and the exact
word 1 call. Require a disjoint beneficial call before testing any veto.
For negative ramps, measure whether the observed offset ordering survives
without the known sign. Preserve all weak-block stops and endpoint gates.

## Reproduction

Use the [603c environment](train603c-results.md#reproduce) from the root.

```sh
work=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/mirror603d.py "$work/mirror"
python3 -B tests/wid0_integrity/mirror603d.py "$work/mirror" --cached
```

Require exact integer counts, scores within 0.000001 of displayed values,
and native replay below 1e-10 absolute. Score columns give word, delay,
zero-based winner rank (−1 outside list), list size, then full score,
training-selected alignment and held score for original and winner.
