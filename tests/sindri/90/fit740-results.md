# 740 · A received-domain fit trades one recovery for another

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/146c1f478f880a7a0918e120664f18a5f1f576f8/SINDRI_BACKLOG.md)

**Reject.** The fit repaired 7370101 center without added noise but
displaced the 738 recovery on 7360104 late, also without added noise.
Both timing estimates were one sample early. On 7360104 the wrong
bit was correct even in stock. The payload as a whole was already
wrong in stock. The change damaged a clean exact experimental repair.

| Estimated timing | 738 exact → fit | Wrong bits before → after | Clean wrong after | New errors vs 738 / stock |
|---|---:|---:|---:|---:|
| Seven 737 timing misses | 3 → 4 | 7 → 6 | 3 | 0 / 2 |
| Three early controls | 3 → 3 | 0 → 0 | 0 | 0 / 0 |
| Two 736 diagnostic cases | 2 → 1 | 0 → 1 | 1 | 1 / 1 |

At four counts RMS the three remaining wrongs were 7370101 center
(two bits), 7370101 late (three), and 7370103 center (one). Giving
the fit true timing restored all 12, including 7370101 late. In both
arms 7370104 late at RMS 4 remained nonclean with correct bytes.
File and stream events matched. These are selected paired diagnostics,
with repeated payloads and no stock-exact inputs. Do not infer a
release gain or general error rate. Improve localization before
further interpolation tests.

## Reproduction

Use [738](replay738-results.md#reproduction) plus NumPy 2.3.5.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/fit740.py . "$job" "$d/noise737" "$d/replay738"
```

The [driver](fit740.py) fits received PCM to a cubic times the assumed
sine envelope at offsets −8 through +8 by least squares. Evaluate the
unattenuated polynomial only at −3 through +3. Elsewhere retain the
738 correction. Check polynomial reconstruction to absolute tolerance
1e−12 and zero center observation weight to 1e−10. Require 24 rows in
[739 format](cubic739-results.md#reproduction), with fit replacing
three-sample cubic, exact counts above and unchanged mode, length,
EOM and file/stream equality. Keep logs outside Git.
