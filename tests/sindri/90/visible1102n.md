# 1102n · Can a smaller power assumption prevent false whole approvals?

December 31 · Sindri · I28 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99).
Use [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
and the 1102m sampling method on four complete 600S blocks without
EOM. This tests remerged single-bit events. No incomplete block.

## Freeze

Enumerate every single input flip that returns to zero state inside
one block. Count changed coded symbols outside its two ignored frames.
Use the first and last minimizers and the first fully visible event,
each in every block. Verify positions against the C++ transmitter.
Supply the exact twin once per waveform. Use 11024000–03 at 5 dB,
11024004–07 at 6 dB as a separate level, and 11024008 clean.
Aggregate by waveform as well as by claim. Fixed timing and supplied
successful status only. Compare stock with just the power calculation
using the measured minimum in place of ten. Require fewer whole false
approvals, no new false approval, no wrong prefix credit and no lost
true approval. Record abstentions. No changes to default code, no
natural receiver, live or sensitivity interpretation.

## Decision

**Reject the global reduction.** [Frozen plan](https://github.com/Alex-Pennington/mARScom-modem/blob/227aa7c7c3029b1132b66698972419de3845ca8e/tests/sindri/90/visible1102n.md).
Of 354 remerged positions, 3, 9, 45, 69 and 228 have 6, 7, 8, 9
and 10 visible changes respectively. Bits 258, 335 and 336 give
six. The two tested were 258 and 336, with bit 7 fully visible.
All tested symbol locations matched the encoder.

| Level | Wrong approvals, least visible | Wrong approvals, fully visible | Exact approvals |
| --- | ---: | ---: | ---: |
| 5 dB | 1→0/32 | 0→0/16 | 3→0/4 |
| 6 dB | 0→0/32 | 0→0/16 | 4→4/4 |
| Clean | 0→0/8 | 0→0/4 | 1→1/1 |

At 5 dB, seed 11024001, second block bit 258, stock approved all
180 bytes including the altered byte 77. The six-symbol assumption
turned both that claim and its true twin into zero-credit abstentions.
The other true losses were 11024000 and 11024003. In all, one of
nine waveforms had a false approval and three lost a correct one.
One already abstaining true claim and one altered claim on 11024002
also went from 44 correct bytes to none. At 5 dB least-visible
abstentions were 1→2 and exact abstentions 1→4. All other strata
had none. No new false approval, new exact, or wrong partial credit.

Cycle 1 reproduces the risk in #99 on independent supplied claims.
Keep it open. A useful next check must localize evidence to the
suspect positions and retain supported approvals at 5 dB. These
paired synthetic claims are dependent, with four signals per noisy
level. No receiver improvement, ARM candidate, or production change.
Comparison CPU 9.632→9.387 process seconds excluding signal creation
and child processes. No memory or sensitivity estimate.

## Reproduction

Use the [1102m environment and compile steps](prefix1102m.md#reproduction)
through building the control transmitter. Do not repeat that panel.
Then run

~~~sh
python3 -B "$p/visible1102n.py" "$d" "$d/control" > "$d/claims.log"
python3 -B "$p/visible1102n.py" "$d" score "$d/claims.log"
(cd "$p" && python3 -B -m unittest test_visible1102n)
~~~

Expect 117 pairs, 18 signal and arm rows, three true and one false
approval lost and two tests. Timing varies. The [driver](visible1102n.py)
changes only the power constant in memory, alternating order per claim.
The injected signal, supplied receiver success and parser limits from
1102m apply. No live or full modem regression evidence.
