# 681 · First-block quality does not distinguish wrong signs

December 28 · Sindri · P0 I15 · Preliminary offline streaming diagnostic · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3ef4cd633dddae0193b3ae5ef801d802ec85d05a/SINDRI_STATUS.md)

**Reject a high-quality-only veto.** Among offset 4 streams with a negative
center tap at frame 15, the [680](split680-results.md) exact split controls
scored 7.52–7.93 dB on block zero. The same early signature gave wrong
passes both above and below that range. A single monotone cutoff cannot
keep those exact cases while catching all these wrong passes.

| Noise level | Intact quality, dB | Sustained step quality, dB | Exact intact / step | Wrong step |
|---|---|---|---|---|
| None | 40.00, 40.00 | 36.75, 36.75 | 2/2, 0/2 | 2/2 |
| +3 dB | 4.51, 4.38 | 1.92, 1.87 | 2/2, 0/2 | 2/2 |
| +6 dB | 6.50, 6.42 | 4.17, 4.07 | 2/2, 0/2 | 2/2 |

All six steps emitted a passing wrong first block before finish and
accepted an explicit ending at 100 of 300 bytes. Six paired exact losses
relative to intact, no gains or extensions. Two payloads, reused noise
draws, deliberately placed inverse marker. This compares impairments on
stock, with no receiver change or prevalence estimate. No new I16 cases.
Each step had 277 opposing frames and 680–686 native errors on the
first 686 bits. The other sign replayed that prefix exactly. The alternate
never controlled delivery.

## Reproduction

Use [679](state679-results.md) tools and the scratch paths from that run.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/quality681.py" "$d/r652/stock" "$d/state" "$d/noisy"
```

[Driver](quality681.py) uses seeds 6810101/2, nominal 7,000 RMS and
48 kHz white noise referenced to 3 kHz. Starting at frame 36, add the
same normal draws within seed scaled for each SNR. Scale the entire
signal by 0.32 on every arm including no-noise, round and fail on
saturation. The first 16 measured frames per arm matched across levels.
All 12 observed streams matched stock. Output gives seed, arm (0 denotes
no noise), offset, negative center tap flag, native and alternate prefix
errors, success, sequence, length, exact, span and block-zero dB, passing
wrong first block, same before finish, extension and opposing frames.
Compare integers exactly and displayed quality within 0.01 dB.
