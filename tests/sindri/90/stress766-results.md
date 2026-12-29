# 766 · A fractional advance and an echo reverse correct decisions

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6ebfdb17efef521db1da940fcfc222c3063f142d/SINDRI_BACKLOG.md)

**Reject the [765 comparison](rival765-results.md).** The alternate
would corrupt exact bytes on 7610104 advanced by 0.45 sample at bit
1768 and on fresh 7660104 with an echo at bit 1898. Both are
single-bit losses on clean native events. No receiver output changed.
All four 7660103 observations remain one bit wrong. Only the original
sentinel had gains. No independent recovery.

| Paired group | Stock → selected exact | Gains / losses | Wrong selections |
|---|---:|---:|---:|
| 7610104 four conditions | 1 → 3 | 3 / 1 | 1 |
| 7660101–104 aligned | 3 → 3 | 0 / 0 | 1 |
| Fresh advance | 3 → 3 | 0 / 0 | 1 |
| Fresh delay | 3 → 3 | 0 / 0 | 1 |
| Fresh echo | 3 → 2 | 0 / 1 | 2 |

Each seed shares noise draws across conditions. Use the 761 noise
settings on every seed, including odd seeds. Apply a 65-tap
Kaiser-windowed sinc at ±0.45 samples or add a copy delayed 20
samples at 0.25 amplitude before noise. All 20 have a unique weakest
bit and fitted lag zero. All native file and stream events match
with clean EOM. Next fit channel taps only where alternatives agree.

## Reproduction

Use [765 prerequisites](rival765-results.md#reproduction). Supply
an unused private scratch folder.

```sh
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/stress766.py
python3 -B "$p" . "$job" "$d/cache761" "$d/cache766" > "$d/stress766"
python3 -B "$p" check "$d/stress766"
```

The [checker](stress766.py) requires the 20 input keys, the original
sentinel result and one-bit accounting. Require the table above.
Keep all arrays and logs outside Git.
