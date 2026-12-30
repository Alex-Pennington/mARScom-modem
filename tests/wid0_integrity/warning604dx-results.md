# 604dx · Two disagreements flag the residual but supply no repair

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Advance the warning to disjoint diagnostics only.** Requiring
both union leaders to differ from stock flags 4801523/2 and none
of 33 correct words. Either disagreement also flags an exact
refinement in the same message. The two alternatives on block 2
are 28 bits apart, with neither correct.

[Plan](bypass604dw-results.md#next-check-604dx) ·
[analysis](warning604dx.py) · [test](test_warning604dx.py).
Use the same observed correlations with the union finger mask,
trained separately on the first and refined words. Reconstruct
both training decisions and check the archive payload word.

| Seed / block | First errors | Stock errors | First-trained errors | Refined-trained errors | Both differ from stock |
|---|---:|---:|---:|---:|---|
| 4802507 / 3 | 18 | 0 | 0 | 0 | No |
| 4802507 / 5 | 24 | 0 | 0 | 0 | No |
| 4801523 / 1 | 25 | 0 | 0 | 2 | No |
| 4801523 / 2 | 19 | 27 | 8 | 22 | Yes |

On 30 remaining words all four decisions were exact. One selected
error cannot establish sensitivity. These correlated decisions
provide neither validation of an endpoint nor a reason to suppress
delivery. No receiver change.

## Reproduce

Use the same X and B after [604dv](consensus604dv-results.md#reproduce)
and [604dw](bypass604dw-results.md#reproduce). Match counts exactly.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/warning604dx.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_warning604dx)
~~~

## Next check 604dy

Sindri, I01 / R03. Freeze one EEE and WWW per source and −5 / −3 dB
at 0.5 ms, #39 primary exclusions, full 40-bit payload words only,
correct length and zero stock recovery calls. Take the lowest SHA-256
of ASCII 604dy-{seed} per cell. ARM64 seeds 4803416, 4806642, 4800705,
4806375 and x86 seeds 4903733, 4909079, 4902175, 4901357. Verify
stock parity, count every non-marker word once. Require both
disagreements to detect every damaged block and every wrong message
with no flag on an exact block or exact message. Report either
disagreement separately. No substitutions or delivery changes.
