# 604dw · The alternate-pattern check skips a damaged word

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Keep the native checks.** On 4801523/2 the first pass has 19
errors. Refinement increases that to 27. Quality 0.256139366 is
within the native recovery interval [0.25, 0.32). The alternate
pattern loses, so recovery is skipped. The exact 4801523/1 word
has nearly the same quality and also skips recovery after refinement
removes 25 errors. No evidence here that broadening recovery is safe.

[Plan](consensus604dv-results.md#next-check-604dw) ·
[observer](bypass604dw.py) · [tests](test_bypass604dw.py) ·
[native conditions](../../third_party/m110-modem/src/m110d/appd_walsh.h).

| Seed / block | First → refined → final errors | Quality | Re-encoding agreement | Alternate wins |
|---|---:|---:|---:|---|
| 4802507 / 3 | 18 → 0 → 0 | 0.282316 | 0.8250 | No |
| 4802507 / 5 | 24 → 0 → 0 | 0.287260 | 0.9250 | No |
| 4801523 / 1 | 25 → 0 → 0 | 0.258919 | 0.7750 | No |
| 4801523 / 2 | 19 → 27 → 27 | 0.256139 | 0.7875 | No |

Of 34 non-recovery payload words across five disjoint 604dv signals,
the other 30 were exact at all three stages. Among the 33 correct
controls two had quality no higher than the damaged block and three
had agreement no higher. Their minima were 0.243868 and 0.5875.
Neither minimum test isolates the failure. All five waveform hashes
and observer records matched local baselines, with archive stock
parity. 4903903 supplied four of the controls.

Recomputing the two fixed rankings on the earlier saved sets matches
the 604dt score differences to 1e−12. Agreement would restore one
message (4807680, 13 → 0) but change three wrong messages (4906657,
51 → 26, 4808480, 21 → 19 and 4902755, 31 → 14). Each has a
second damaged word where the rankers disagree. These are arithmetic
substitutions only. No receiver, population or live delivery claim.

## Reproduce

Use B with 604dq and 604dr arrays and the archive604de executable.
Use the [604dv environment](consensus604dv-results.md#reproduce).
Build baseline if missing. Match counts exactly, displayed metrics
within 1e−6. Keep B outside Git.

~~~sh
P=tests/wid0_integrity
test -x "$B/baseline" || python3 -B "$P/kit604ab.py" "$B/baseline"
OPENBLAS_NUM_THREADS=1 python3 -B "$P/bypass604dw.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_bypass604dw)
~~~

## Next check 604dx

Sindri, I01 / R03. On the saved 34 non-recovery words, recompute
the two 604aq union leaders trained on first and refined decisions.
Test a warning when either leader differs from the final word,
then require both to differ. Require detection of 4801523/2 with
no warning on 33 correct controls, in particular all three correct
refinements. Check whether the leaders agree on the exact word or
another wrong value. No substitution, endpoint or protection change.
