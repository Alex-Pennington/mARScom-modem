# 807 · Constant 150S DFE input gain passes a narrow preliminary screen

December 29 · Sindri · P0 I22 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7b1a17883ad82f3a66bc104f5186ac7a1cfaf9d7/SINDRI_STATUS.md)

**Submit for ARM64 validation.** One of four fresh noise cases gained
accepted exact delivery, with zero losses. Fresh combined accepted exact
7/8 to 8/8. Only one discordant independent pair, two-sided sign p = 1.
No inference of general gain. No production change.

| Paired group | Noisy stock → trial exact | Clean stock → trial exact | Stock wrong bits cleared |
|---|---:|---:|---:|
| Discovery 8030101–104 | 1/4 → 4/4 | 4/4 → 4/4 | 14, 0, 22, 6 |
| Fresh 8070101–104 | 3/4 → 4/4 | 4/4 → 4/4 | 0, 0, 32, 0 |

[Trial](stream807.py) doubles every complex input passed to the streaming
150S DFE after pretraining. It uses no known stress window. The test
copies the growing input vector for isolation. This may be expensive
and is not a production implementation. No change to file results,
preamble, phase tracker or decisions outside the normal receiver path.
Same [803](fresh803-results.md) localized Gaussian challenge and matched
clean pairs. Each paired input matched by PCM and reference. Every
stock and trial stream accepted 240 bytes with sequence EOM and emitted
22 early records. All four stock wrong passes were in record 7.
No new errors, wrong passes, missing markers, fallback or loss under
trial. Other levels, fading and longer messages remain untested.

## Reproduction

Use [683 setup](reliability683-results.md#reproduction), cluster
97a4513, modem 8441166, Linux x86_64, GCC 14.2 and Python 3.12.16.
Retain the [803](fresh803-results.md) log outside Git. In research checkout

```sh
python3 -B "$p/stream807.py" . "$job" > "$d/807"
python3 -B "$p/check807.py" "$d/807" "$d/803"
```

[Checker](check807.py) requires 32 verified observations on 16 signals,
unchanged file output, one or more fresh accepted gains and zero losses,
new errors, wrong passes, wrong accepted messages, marker failures or
fallback. Expect exact counts above. Test independently on ARM64 with
additional seeds, unstressed controls and varying noise. Require the
same protections across every arm. Separate resource cost from accuracy.
