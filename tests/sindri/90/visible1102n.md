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
