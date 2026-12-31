# 608 · Estimate channel gain without trusting the first word

December 31 · Sindri · P0 I01 / I03 · cycle 1. Fresh simulation.
The [607 delay tests](flank607-results.md) are parked. This test
uses neither a new delay nor a new RAKE finger.

In both [Walsh tables](../../third_party/m110-modem/src/m110d/appd_walsh.h),
the four candidate sequences share every fourth chip. On the other
chips the four signs cancel. The mean of the four correlations
therefore gives a channel reference without choosing the transmitted
dibit. Unlike [514](timing514-results.md), use that reference on
the native active fingers to generate two new closed trellis paths.
The two estimates share samples. Agreement is not independent evidence.

## Frozen pilot

- Preserve the original first pass, decisions, recovery and EOM scan.
  For SHORT, identify a nonweak word with mean quality below 0.32,
  first pass different from refinement and no change by native recovery.
  Use only a unique such interior word before the final payload
  word at an identified byte-aligned stock marker.
- Per active finger use the carrier-compensated mean at neighboring
  Walsh intervals, excluding the scored interval. Use triangular
  weights with radii 5 and 11, separately. Retain standard max-log
  metrics, interleaving and closed-path decoding. Substitute only
  on whole-word agreement between the two paths, after rescanning
  and preserving the first EOM. Never use truth or channel settings
  in selection. Leave incomplete bytes alone.
- Use the [607 design](flank607-plan.md) shifted by 200 seeds,
  26123500–26123515. Keep all 40 paired inputs, with both single and
  dual paths eligible. No extension or tuning. Count each complete
  message and changed wrong, and distinguish eligibility, agreement
  and edits. Measure thread CPU including both extra decodes.
- Require a new exact delivery and a preserved stock-exact message
  with both alternatives computed. Reject any exact loss, new or
  changed wrong, changed fragment, endpoint, clean control or noise
  EOM. Keep the native delay gate and all prior protections.
