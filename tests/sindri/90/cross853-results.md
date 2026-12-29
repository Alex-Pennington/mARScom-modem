# 853 · More history moves two errors into a passing record

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f34c787e4b85760eb77775674ceda2f6d5b7e90a/SINDRI_STATUS.md)

**Reject longer history as a safeguard for bit 1799.** At the
native decision the lower noise level put the first error at 1799
on both payloads. At the higher level both first errors were 1800.
Full-history decoding made bit 1799 wrong on all four steps, adding
two errors at that position relative to the online decisions.
No production or final acceptance change. Stock passed record 9,
failed record 10 and rejected all four streams. All four matched
dip controls gave exact accepted native prefixes.

| Step | Sigma | First error | Native errors | Bit 1799 cost gap, 35 / 36 / full |
|---|---:|---:|---:|---|
| 8500101 original | 900 | 1799 | 90 | −148 / −148 / −138 |
| 8500101 crossover | 9000 | 1800 | 80 | 42 / 42 / −59 |
| 8500102 original | 9000 | 1800 | 66 | 15 / 21 / −40 |
| 8500102 crossover | 900 | 1799 | 82 | −96 / −96 / −62 |

Each pair holds payload, Gaussian draws, shift and duration fixed.
Only two independent payloads. The [845 cost](margin845-results.md)
is negative when the best path carrying the wrong target wins.
No errors in records 0–8. [851](visibility851-results.md) establishes
the timing on the original cases. This comparison uses a separate
decoder only to test the influence of later observations.

## Reproduction

Use the [850 logs and builds](unmarked850-results.md#reproduction).

```sh
python3 -B "$p/cross853.py" "$d/build846" capture "$d/build847" > "$d/853"
python3 -B "$p/cross853.py" "$d/build846" "$d/850" "$d/853"
```

The [checker](cross853.py) compiles the native driver at 7277795,
binds all 2152 payload bits including flushed output, recomputes flags
and checks constrained costs against native decisions. Require the
exact table. Next measure the first sign reversal and compare the
original replay at record 9 creation. Any change to earlier records,
invented marker or newly wrong bit fails the diagnostic.
