# 604dv · Five correct word choices still leave a changed wrong message

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject direct substitution.** On five disjoint signals the
agreement rule selects an exact word at every changed recovery.
Two messages would become exact. A third would change and still
be wrong, failing the frozen criterion. At 4801523 the only
recovery call is block 0. Both archive arms have 27 errors at
block 2, outside the rule.

[Plan](fixed604du-results.md#next-check-604dv) · [observer](consensus604dv.py)
· [tests](test_consensus604dv.py). Keep native unless both fixed
rankers select the same word with both margins above 1e−8. No fitted
weights. One changed payload call per case, no marker changes.
Each pool contained the reference. Counts below are bit errors.

| Seed / block | Incoming | Native | Balanced | Equal | Kept | Payload stock → shadow |
|---|---:|---:|---:|---:|---:|---:|
| 4806972 / 4 | 19 | 15 | 0 | 0 | 0 | 15 → 0 |
| 4801523 / 0 | 0 | 13 | 0 | 0 | 0 | 40 → 27 |
| 4903903 / 0 | 21 | 22 | 0 | 0 | 0 | 22 → 0 |
| 4802507 / 4 | 21 | 0 | 0 | 21 | 0 | 0 → 0 |
| 4805598 / 10 | 22 | 0 | 0 | 0 | 0 | 0 → 0 |

Full-payload exact 2/5 → 4/5 by arithmetic with all other words
held fixed. Zero exact losses or new wrong accepts, one changed
wrong. The failing switch had margins 0.234797 and 0.245312,
both larger than those for 4806972 (0.233048 and 0.170309).
Increasing either minimum cannot separate these while preserving
both repairs. No x86 exact control or x86 −3 short case was available
in the frozen remainder. All local waveform and record comparisons
and stock archive checks passed. Local x86_64 observations only.
No end-to-end receiver result, ARM candidate or gain claim.

## Reproduce

Prepare the verified X and temporary B as in [604dq](reach604dq-results.md#reproduce).
Only the archive604de executable is required in B. Use the 604dt
environment. Require exact counts and agreement with margins to 1e−6.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/consensus604dv.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_consensus604dv)
~~~

## Next check 604dw

Sindri, I01 / R03. First replay the agreement calculation on stored
604dq and 604dr scores to check multi-block residuals. Diagnose
4801523/2 outside recovery on the five 604dv signals. Compare first
pass, refinement and final words, weak status, block quality, alternate
wins and re-encoding agreement. Check both archive stock and observer
parity. Determine whether this block is outside recovery because of
quality or alternate wins. Test if it is the unique minimum in quality
or agreement among non-recovery payload words. Require a strict gap
versus every correct non-recovery control. No label-based gating.
