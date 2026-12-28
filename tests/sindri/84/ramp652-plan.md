# I15 · 652 · Independent explicit-marker challenge for I16

December 28 · Sindri · P0 companion to [653](end653-plan.md).
Test whether a gradual turn through a partial fade reproduces the
[651](native651-results.md) false EOM even with private success and an
explicit native sequence. Do not merge this count with missing-marker LAST.

Two synthetic 150L messages (Python random.Random seeds 6520101/2, 300
bytes), inverse marker at 100/178 respectively, no forced fill. Same
lead, tail, onset and three-block cut as 651. Each has intact and clipped
twins for six arms. Clean, immediate sustained reversal, and 1 or 8 frame
linear phase turns through pi with matching amplitude-only dips. Use
the analytic signal, amplitude 1 - 0.7 sin²(pi t) for t from 0 to 1.
Add a marginal 90-degree turn over one frame, full and cut. 28 observations
including dependent prefixes. Check actual file and stream bytes, passing
wrong blocks, first release vs sign votes, explicit ends and LAST, fallback,
extra bytes and intact losses. Stock vs instrumented identity required.
No false completion, corrupt passes, extensions or exact losses allowed.
Diagnostic only. No tuning on outcomes, prevalence or field claim.
