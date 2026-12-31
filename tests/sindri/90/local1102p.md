# 1102p · Does a competing bit explain the observed data better?

**December 31 · Sindri · I28 cycle 2 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99)**

[Reducing assumed visibility everywhere](visible1102n.md#decision)
lost three true approvals. [Changing only the first frame](edge1102o.md#decision)
left a false approval with eight visible symbols. Test a localized
alternative on the same [#103 baseline](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480).
This is an offline playback test on supplied claims. It does not measure
spontaneous receiver errors or release a new payload.

## Freeze before collecting

Use the 1102n noise convention and fixed-timing harness. Four complete
600S blocks without EOM, 180 bytes. For each block change exactly one
input bit at 258, 335, 336 (six observed symbols), 24 (eight at the
block-edge control), or 7 (ten, full visibility). Add the exact claim
once per waveform. Check all changed symbol locations against the
transmitter. Each case gets a stock and trial run with identical input,
alternating order, both parser settings and a failed-receiver guard.
No tuning between groups.

| Group | 5 dB | 6 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11026000–03 | 11026004–05 | 11026006 |
| Held out | 11026010–13 | 11026014–15 | 11026016 |

Run the held-out group unchanged unless there is a safety failure in
the first group. Keep exact, wrong, abstention, wrong partial credit,
CPU and peak memory counts separate. Count claims within one signal
as dependent. Leave prior cases out of fresh totals.

## Rule and decision

Keep stock power ten and every existing rejection. Only for an otherwise
fully approved claim, test all 126 single input flips per block which
remerge inside it and have fewer than ten visible changes. Ignore the two
unread frames. Estimate complex gain and noise as in the last-bits check,
reset at block starts. Compare each BPSK point and its opposite using
the difference in squared residuals divided by noise power, capped at
±10 per symbol. Sum on the affected symbols only. Withhold all credit
if any alternative beats the claim by at least ln(504 / 10⁻⁶). This is
a fixed comparison threshold, not a calibrated error probability.
No bit repair, waveform selection or use of transmitted bytes in the
decision. Do not alter non-full decisions. Report any residual failure.

Require fewer false whole approvals including a fresh prevention on
held-out data, no false approval remaining, no new wrong credit or
wrong partial credit, no exact loss, no failed-receiver promotion,
identical strict and ordinary decisions and complete clean controls.
No broadening if unsuccessful. Keep the underlying issue open.
