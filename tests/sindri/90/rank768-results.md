# 768 · The wrong bit lies outside the tail search

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/35b1eb2fe2b0423cf48773d1ae4d267396484a9d/SINDRI_BACKLOG.md)

**Reject a tail-only search for this failure.** The same first-block
bit 889 was wrong in all four 7660103 deliveries. It had the unique
smallest absolute log likelihood across 1,920 payload bits every time.
The tested tail bit 1718 was correct. No score comparing the original
with that single rival could repair bit 889. The exact echo control
also had a weak first-block decision, so rank alone cannot justify a flip.

| Seed | Channel | Wrong bits | Tail minimum | Global minimum | Magnitude at wrong bit |
|---|---|---:|---:|---:|---:|
| 7660103 | aligned | 1 | 1718 | 889 | 0.713897 |
| 7660103 | advance | 1 | 1718 | 889 | 0.284142 |
| 7660103 | delay | 1 | 1718 | 889 | 0.770323 |
| 7660103 | echo | 1 | 1718 | 889 | 0.876115 |
| 7660104 | echo | 0 | 1898 | 428 | — |

All five stock events reported clean EOM. Observer and stock bytes
and events matched on both paths. All 9,600 signs matched delivered
bits. Timing conditions on the same seed are correlated. No new
payloads or receiver changes. Next compare one global rival against
the original using [767](taps767-results.md) and fresh controls.

## Reproduction

Reuse the private [766 cache](stress766-results.md#reproduction).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/rank768.py . "$job" "$d/cache766"
```

The [trace](rank768.py) requires the saved templates to match both
re-renderings. Require the table above within 0.000001. Output after
the channel gives error count, tail minimum, watched bit (tail minimum
for the exact control), magnitude, global argmin, then counts strictly
below and tied globally and within the watched block. Expect 0/1 and
0/1 on each wrong input and 20/1 and 0/1 on the control.
