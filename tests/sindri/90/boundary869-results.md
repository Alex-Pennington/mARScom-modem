# 869 · Playback checks a nonexistent 45th block on clean unmarked 300S

December 29 · Sindri · P0 I22-Q · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f80f5a9f94a822d1e1ea83f86262208475c84f87/SINDRI_STATUS.md)

**Preliminary, real playback of synthetic audio.** The [sizing
prediction](span867-results.md) holds on an exact 990-byte return.
The application checked 45 rows without a parse error. Block 44
passed with probe/data agreement 0.978/1.000. Row 45 scored
0.499/0.485 and was the only NOT VERIFIABLE row. The application
reported 990 checked but 968 verified. This loses credit for 22
bytes without demonstrating corruption or a false verification.

| Mode and seed | Intended bytes | Exact return | Sent blocks | Window rows | Verified bytes | Burst |
|---|---:|---:|---:|---:|---:|---|
| 300S 8690101 | 989 | 990 | 44 | 45 | 968 | UNVERIFIED |
| 600S 8690102 | 1979 | 1980 | 44 | 44 | 1980 | real |

Both unmarked signals span 1,296,240 TX samples excluding silence,
including the preamble and filter transient. Six termination bits
plus padding occupy the final byte in each. Native playback returned
success with EOM clear and every byte exact. The strict application
checker independently decoded a matching length and 12-hex fingerprint.
Two clean file cases, no live or prevalence inference. Keep I22-Q
open. Removing the final row unconditionally could discard a real end.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12, NumPy 2.3.5 and SciPy 1.17.
From the research root build the [847 TX](caller847-results.md#reproduction)
at 7277795 and [678 checker](window678-results.md#reproduce) at
8441166 in one scratch directory, stopping after compilation.
Only the caller TX, playback RX, checker TX and two checker Python
sources are needed. No service. Run the [driver](boundary869.py).

```sh
p=tests/sindri/90
OPENBLAS_NUM_THREADS=1 python3 -B "$p/boundary869.py" "$d/build847/tx" "$c"
```

Require the table and scores to printed precision. Next compare
a marked 990-byte twin with the identical returned data and an
independent unmarked 150S control. Test which rows have physical
support before considering any coverage change.
