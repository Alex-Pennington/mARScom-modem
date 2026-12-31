# 1102s · What stops a correct 1200S claim at 89 or 269 bytes?

December 31 · Sindri · I28 / R34 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99) and
[#102](https://github.com/Alex-Pennington/mARScom-modem/issues/102). Second and final diagnostic cycle on
the two true [1102r partials](qpsk1102r.md#decision). Independent of
the supplied 600S failures in [1102o](edge1102o.md). No decoder or
default changes. Keep natural receiver evidence separate.

## Frozen before collection

Use [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480), 1102r's unmarked four-block
generator, transmitter, timing, 360-byte payload, per-signal true
twin, complex noise and both parser settings. Only two earlier true
partials and the correct and incorrect 11030012 twins are retained.
Check stock reproduction before interpreting them. Exclude them from
fresh counts. Never feed expected bytes or error positions to a rule.

**Hypothesis.** Including the preceding D1/D2 symbols as ordinary
probes reduces one-byte detection power at a later block's first
frame. For each block measure the fit test, far-off counts, first
frame separation and one-byte power before and after resetting
only that soft estimate to the current probes at each block start
as in 1102o. Check that the remaining frames, hard decisions, last
bits test, true waveform and claim are identical. Record the
strongest coded alternative even on true partials to distinguish
local contradictory evidence from lack of power. Require the first
unsupported block to clear and the whole claim to pass. A better
first-frame estimate alone fails.

Use 1102r with the QPSK veto as baseline and the reset plus the same
veto as trial. Retain stock wrong verdicts. Do not grant partial
extensions. Keep the stock result for every changed refusal. Stop
on any newly wrong approval, improper partial credit, true loss or
failed receiver promotion. Require zero false approvals remaining,
retention of the 11030012 veto, and a true whole recovery in both
the retained and held-out groups. No threshold adjustment. If
unsuccessful, park the two retained failures until independent
evidence predicts a change in whole decisions.

## Disjoint controls

| Group | 8 dB | 9 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11032000–03 | 11032004 | 11032005 |
| Held out | 11032010–13 | 11032014 | 11032015 |

Score each fresh waveform in both arms in alternating order on the
true claim and the following individual alterations. Block and bit
indices start at zero. Check each changed constellation point against
C++. Include a first-block control and a fully visible change.

| Block | Changed bits | Purpose |
| ---: | --- | --- |
| 0 | 384 | No preceding block |
| 1 | 384 | Two changes at the first frame |
| 3 | 413 | Minimum visible single |
| 3 | 0 | Full single |
| 3 | 27 and 28 | Adjacent pair |
| 1 | 29 and 32 | Spaced pair |
| 3 | 413 and 416 | Spaced pair sharing the prior single location |

**Distinct check for the #109 gap.** The single-bit veto does not
directly search two-bit events. Independently assess if it misses
any supplied two-bit error with seven visible bit changes. In shadow
mode test all pairs one to six bits apart that remerge in the same
block and have that minimum support. Combine masks by XOR before
scoring. Use the same clipped likelihood rule and the same 1102r
cutoff for this smaller added family. Record false approvals
prevented, new wrongs, true losses and CPU separately against the
unchanged 1102r baseline. Require a fresh held-out prevention,
clean and true controls retained and zero unsupported credits or
false approvals remaining. Do not infer efficacy without a
baseline failure. The shadow test cannot release bytes.

Keep the groups separate, count independent waveforms rather than
claims and require all scheduled observations for any positive
decision. No cluster rerun or promotion on descriptive evidence.
