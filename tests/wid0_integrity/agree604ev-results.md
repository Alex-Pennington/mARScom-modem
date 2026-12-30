# 604ev · Full-word agreement blocks three unsafe phase changes

December 30, 2026 · Sindri · P0 I03 / I01 · preliminary

**Advance to a receiver test only.** Requiring the entire flat
word to agree with the first pass prevents all three unsafe
[604eu](phase604eu-results.md) choices. The remaining switches
repair all 30 payload and 17 marker errors on the selected +8 dB
signal. The four separate signals have no switches. They cannot
confirm a gain. This comparison never rescans EOM.

[Plan](phase604eu-results.md#next-check-604ev) ·
[analysis](agree604ev.py) · [tests](test_agree604ev.py)

| Observations | Words | Stock and flat differ | Switches | Scored bit errors before → after |
|---|---:|---:|---:|---:|
| Five 604eu inputs | 44 | 6 | 3 | 87 → 40 |
| Separate 4809789 and 4808973 | 21 | 1 | 0 | 22 → 22 |
| Separate 4904431 and 4907361 | 20 | 1 | 0 | 19 → 19 |

Keep stock unless the higher flat score exceeds stock by more
than 1e−9 and all 40 flat bits agree with the initial word, including
any fill. Score only available payload and marker bits. The exact
29126423 fragment is preserved. No new wrong bit or changed wrong
word. No claim of actual delivery, cost or interoperability.

The four −3 dB inputs are disjoint from the prior comparison
rosters. No prior targeted replay was found for the selected
seeds. Both correct controls stay exact and both damaged messages
stay wrong. Local x86_64 waveform bytes and normalized records
matched the baseline. All original stock records matched the public
archive, including endpoints 400, 344, 384 and 304 respectively.

## Reproduce

Use X and B from [604eu](phase604eu-results.md#reproduce).
Require exact counts and signal identities. Four targeted tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/agree604ev.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_agree604ev test_phase604eu)
~~~

## Next check 604ew

Sindri, P0 I03 / I01. Build the first-pass agreement check inside
an isolated paired receiver for WID 0 short. Keep stock timing,
weak and recovery protections. Do not override changed recovery
decisions. Require strict flat score advantage and exact agreement
with the flat refined word before reverting a disagreeing stock
refinement to the first pass. Test all nine inputs against observed
stock, two additional paired noise controls and a clean case. Require
actual exact EOM and complete payload on 4802604 +8 dB, no exact
loss, no new or changed wrongs, unchanged incomplete outputs and
no noise completion. If passed, freeze and submit the distinct
guarded candidate for ARM64 with independent cases. Do not repeat
the unconditional flat study.
