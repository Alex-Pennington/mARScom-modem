# 604cf · Shared gains across pairs of intervals

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject fixed adjacent pairs.** [604ce](interval604ce-results.md#next-check-604cf)
froze the words and offsets on 30126424. The correct word now beats
the original rival but seven others outrank it. The new winner has
19 wrong bits. These are retrospective rankings on one signal with
the original search unchanged.

[Observer](pooling604cf.py) records the two complex model columns'
Gram matrix and their inner products with the received samples.
It rechecks the original outputs and every individual interval fit
within 1e−10, adds sufficient statistics before refitting, and
verifies nonnegative loss of explained energy up to rounding. Both
arms give these results. Margin is the best normalized score of truth
minus that of the strongest other word, after maximizing over timing.

| Gain fit | Block 8 rank | Margin | Winner errors | Rank on 3 / 4 |
|---|---:|---:|---:|---:|
| Native 20 ms | 45 | −0.005449770 | 16 | 1 / 1 |
| Adjacent 40 ms | 8 | −0.003243083 | 19 | 1 / 1 |
| Distant pairs, 260 ms apart | 207 | −0.010713734 | 22 | 1 / 1 |
| Shifted 40 ms | 8 | −0.002468925 | 17 | 1 / 1 |
| Mean of adjacent and shifted | 1 | +0.000443873 | 0 | 1 / 1 |

The adjacent fit costs truth 0.023689148 and the old rival
0.035050402, but costs the new winner only 0.019185831. This
explains why a comparison to the fixed rival would overstate success.

**Exploratory follow-up.** Shift the pairing by one 20 ms interval,
leaving the first and last as singletons. That also fails alone.
Average both partitions at each alignment before maximizing. This
retains every sample with equal total weight and removes the choice
of odd or even pairing. On the frozen visits it keeps control margins
+0.023303922 and +0.023932514. The original eight expansion parents
were selected under the old score. A changed search may find a
stronger rival. No receiver benefit established.

## Reproduce

Use [604ce prerequisites](interval604ce-results.md#reproduce) and
its baseline executable in a temporary directory outside the checkout.
Require ranks and error counts above and margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/pooling604cf.py" "$D"
(cd "$P" && python3 -B -m unittest test_pooling604cf)
~~~

## Next check 604cg

Sindri, I01 / R03. Use the mean rule for every native recovery score,
including parent selection and expansion, in a temporary build only.
Verify normalized scores against the frozen calculation on shared
words. Require exact 30126424 in both arms, including blocks 3 and 4.
If that fails, identify the displacement and stop before consuming
fresh holdouts.

If it passes, compare identical inputs for 30126421 (exact control),
29126417 (known wrong), fresh 31126431–31126434 at −3 dB, 31126431
also at +8 dB and noise-only 31126435 at −3 dB. Keep the 604ce
channel settings and draw order. Require at least one fresh exact
gain, zero paired exact losses, zero new wrongs, no new noise
completion, no increased delivered errors or truncated previously
correct prefixes. Count signals once and report arms separately.
This is a small preliminary screen only.
