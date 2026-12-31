# 1102q · Which bytes can the 600L check support?

**Sindri · December 31 · I07 cycle 2 · [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100).**
[1102m](prefix1102m.md#decision-on-the-frozen-test) exposed a wrong byte
inside a credited prefix. A second claim had a correct prefix but an
incorrect uncredited byte. Rejecting both prefixes would lose valid credit.

## Frozen comparison

Use the [#103 baseline](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
and the [1102m generator](prefix1102m.py). Work offline, fixed timing,
two 360-byte 600L blocks without EOM, supplied claims. Hold the physical
signal constant for both arms. Alternate which arm runs first.

Only when stock abstains with 359 bytes, use the first block's available
data and probes. Exclude its last two frames. Use the capped BPSK fit
and probe noise floor of the existing final-bit check. Allow all paths
through the last 48 input bits with zero initial difference and any
final state, including remerged differences. At each byte boundary
355 through 359 compare the summed likelihood of paths which differ
somewhere in the proposed prefix to those which agree throughout it.
Both sides sum over every possible remaining suffix, including the
uncredited byte. Cut credit immediately before the first byte where
the ratio reaches one million. This is a fixed score threshold, with
no claim of calibration. Never increase credit or change a verdict.
No access to truth, seed, error position or the next block in the rule.

| Group | 5 dB | 7 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11028000–05 | 11028006 | 11028007 |
| Held out | 11028010–15 | 11028016 | 11028017 |

For every signal pair exact and altered clips with first changes
6, 8, 9, 12, 16, 20 and 25 bits from the first block boundary.
Six and eight affect the uncredited suffix only. Also compare full
signals with correct claims and changes at distances 6 and 16.
Check altered locations against the C++ transmitter. Score once per
claim and report by independent signal. Keep prior cases out.

## Decision criteria

Proceed unchanged to the held-out group unless a fresh safety failure
requires stopping. Require fewer wrong credited prefixes with at least
one prevention on held-out inputs, zero remaining wrong credits, no
loss of any correct leading byte compared with stock, including on
suffix-only changes, and at least one credited suffix-only control.
Require no wrong whole approval, new wrong, exact loss, altered verdict,
failed receiver promotion or disagreement between strict and ordinary
parsing. Report whole-message exact counts and abstentions separately.
The gate compares against stock and cannot turn prior abstentions
into successes. Keep all protections. Park without progress. No live
receiver, sensitivity, interoperability or production inference.
