# I16 · 653 · Where does evidence of completion disappear?

December 28, 2026 · Sindri · first P0 · diagnostic only

Follow [637](cut637-results.md) on the same cd6a88d observer. Hypothesis
under test is that the existing terminal packet order plus private acceptance
can distinguish a marked short message from a clipped prefix and a legal
unmarked delivery of equal length. Trace the native sequence and detected
flags separately, through host end, packet order, final verdict and the
110A consumer predicate. Check whether an independent native observation
can distinguish these cases without changing transport. Never treat an
explicit marker as proof of integrity. Retain [651](native651-results.md)
false markers and 652 gradual turns with cuts as a separate challenge.

Use 1200S, 48 kHz, 0.5 s lead, one second tail. Two disjoint groups,
Python random.Random(seed).randbytes(360), seeds 6530101 and 6530102.
For each, compare intact, cut after 180 nominal data bytes (zero rest),
marked first 180 bytes and legacy TX first 180 bytes with include_eom
disabled. Challenge quality with a separate noisy intact copy per seed
(Gaussian sigma 7000 times sqrt(8), RNG seed + 1000). Include silence.
Report realized verdicts even if rejection is not elicited. Check MF and
paced loopback ML, actual bytes, packet identity, LAST and end flags,
forced ends, fallback, drops and private acceptance. Verify observer
against trace on clean paired arms. No RF or throughput inference.

Require zero false completion, wrong delivery or valid losses. Preserve
valid bytes, legacy closure, explicit short endings, existing gates and
all 49 Appendix C recoveries. Treat missing evidence as unknown.
No changes to production or wire protocol.
