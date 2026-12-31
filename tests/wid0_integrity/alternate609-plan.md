# 609 · LONG first-block correction on separate fades

December 31 · Sindri · P0 I05 / I01 · cycle 1. Preliminary offline pilot.
The [earlier LONG cases](error-localization.md) show that the second
pass can reduce many errors without repairing the complete message.
A [shorter averaging window](rescore-results.md) made both worse.
Keep the native window, tracking, finger selection, block checks and
agreement thresholds. Never replay the historical seeds.

## Hypothesis and intervention

If first-pass errors contaminate neighboring channel estimates, training
once more from the refined decisions may recover the whole first block.
Preserve the stock decode. Only consider an identified LONG message with
a byte-aligned marker beyond the first 576 bits. Only retry the first
nonweak block at position zero, when initial and refined bits differ.
Repeat the native triangular ±8 neighbor estimator once using the refined
codeword as training, then the same tail-biting decoder. No iteration.
Compare the proposed and stock re-encoded dibits where they differ.
Estimate gain using only nearby symbols where both paths agree. Sum the
real correlation advantage separately using earlier and later neighbors
over the same ±8 span with the original triangular weights on active
fingers. Require both totals strictly positive. These scores share the
data and are not independent. Recheck the first EOM after the substitution
and preserve its position. Never use truth, seed, channel or SNR in selection.

## Frozen panel and gates

Use the order523 fixture with draw order 2, 120 bytes, 20 preambles,
9600 Hz, 300–2700 Hz, equal-power 0/1 ms paths at 0.5 Hz Doppler.
Seeds 26123700–26123704 each supply all four ±75 Hz and ±100 ppm
corners at −5 dB. Two fresh +8 dB controls (705 and 706), then two
filtered noise controls (707 and 708) at nominal −5 dB. Alternate
offset signs (−/− then +/+) within both control groups. Counterbalance
receiver order. Total 24 paired inputs. No extensions. Treat the five
stress seeds as clusters and the two controls of each kind separately.

Require a fresh wrong-to-exact message, at least one exposed preserved
exact, no exact loss, no new or changed wrong, no changed incomplete
payload, marker or clean control, and no noise EOM. Measure CPU including
all extra scoring. A gain on a simulated message is preliminary only.
No estimate of dB at fixed delivery probability from this panel.
