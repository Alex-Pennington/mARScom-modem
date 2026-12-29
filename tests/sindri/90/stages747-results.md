# 747 · The fitted pre-fade noise term introduces both persistent errors

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b512d11ad42d6ec24ddb25d23948664f4e367cc7/SINDRI_BACKLOG.md)

**Test noise-aware interpolation next.** For both true-center
failures in [746](split746-results.md), fitting the clean signal and
restoring the actual pre-fade noise with unit gain gave exact bytes.
Applying the same fit to the signal plus pre-fade noise introduced
both persistent errors, plus one extra bit on 7420102 early.
Quantization left these error sets unchanged. Adding post-fade noise
removed just the extra bit. The stage order matters. This does not
prove any noise term sufficient in isolation.

| Seed, position, RMS | Model only | Include pre-fade noise in fit | Round observations | Include post-fade noise |
|---|---:|---:|---:|---:|
| 7420102 early 4 | 0 | 2 | 2 | 1 |
| 7420102 late 4 | 0 | 0 | 0 | 0 |
| 7420104 late 4 | 0 | 1 | 1 | 1 |
| 7420104 early 1 | 0 | 0 | 0 | 0 |

Entries are wrong payload bits. Only the central seven samples
change between columns. Elsewhere use the complete 740 correction,
including all noise. The reference inserts the actual pre-fade PCM
at those seven positions. All references were exact. Each stage
gave a clean EOM with matching file and stream results. The reference
and first stage require unavailable truth and cannot be delivered.

## Reproduction

Use [746](split746-results.md#reproduction). The [driver](stages747.py)
requires exact reproduction of the rounded fade, original full PCM,
paired mode and end markers and final wrong counts.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/stages747.py . "$job"
```

Require the 16 stage rows above. After the stage name expect wrong
bits, overlap with final errors, introduced and removed errors relative
to the preceding stage, then squared PCM error summed over seven samples.
Keep logs outside Git.
