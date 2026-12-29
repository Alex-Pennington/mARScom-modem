# 765 · The waveform favors the other value at bit 1768 on one seed

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/949385c731ea8380157d7eaef8b46d47411278ce/SINDRI_BACKLOG.md)

**Challenge synchronization and echoes before interpreting this
diagnostic.** The alternative corrected the [764](tail764-results.md)
error at full and quarter level. It retained the correct weak bit
on the zero-minimum repair. Both gains share one waveform source.
No new seed had a stock error. All native events had clean EOM.
The comparison runs after decoding and leaves events unchanged.

| Group | Unique weakest | Stock → selected exact | Gains / losses | New wrong bits |
|---|---:|---:|---:|---:|
| 761 full, low and one prior repair | 5/9 | 7 → 9 | 2 / 0 | 0 |
| 765 full and low | 4/8 | 8 → 8 | 0 / 0 | 0 |

Identify the unique minimum absolute likelihood among the second
block's 384 payload bits, using the selected native variant. Ties
stay unchanged. Render the original and the one-bit alternative.
Estimate one positive level and lag within ±24 samples using only
regions where both renders match across that range. Choose the
alternative only if its squared error on differing samples is smaller.
All nine contested fits had lag zero. This diagnostic assumes a
240-byte payload, native waveform and a single-path amplitude model.
No independent gain, field validity or production release is established.

## Reproduction

Use [764 prerequisites](tail764-results.md#reproduction). Restore
the saved 761 observations and generate fresh 7650101–104 with the
same channel, levels and paired Gaussian draws seeded by payload seed
plus 37000000. Compare original and instrumented events on both paths.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/rival765.py
python3 -B "$p" . "$job" "$d/cache761" > "$d/rival765"
python3 -B "$p" check "$d/rival765"
```

The [checker](rival765.py) reports inputs, unique minima, exact before
and after, gains, losses, added and removed errors, then clean wrong
before and after. Require the table above and no flip on any fresh
input. A positive score difference favors the alternate bit.
