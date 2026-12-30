# 604fh · Stored power reproduces the 25-bit failure

December 30 · Sindri · P0 I01 / R03 and R05 · preliminary diagnostics

[Scope and original measurements](state604fg-results.md#next-check-604fh)
· [Field transfers](fields604fh.py) · [Tests](test_fields604fh.py)

**On 4805682 A, swapping only the stored side-finger powers at
word 2 creates the same 25 wrong bits as exchanging the entire
finger bank. The receiver reaches EOM at 296 bits.** Swapping
only the complex gains preserves exact delivery. Both native
histories deliver exactly. This is an injected mixed state.
Exposure during an ordinary unmodified decode remains unproven.

## Reciprocal controls

T is timing, C carrier, G complex finger gains and P smoothed
finger powers. On 4805682, P and G+P produce identical first,
refined and final decisions for each direction. In the reverse
direction both substitutions leave the message exact. Copying
T+C+G in that direction reconstructs the 25-error state. T+C+P
matches the donor first and final words both ways. All seven
configurations in both directions preserve all 352 bits on the
separate 4902120 control.

On 4905845, the following are first / final distances in bits
to the opposite history. All outcomes are still wrong at bit 304.

| Copied fields | A receiving A+B | A+B receiving A |
|---|---:|---:|
| Self | 26 / 26 | 26 / 26 |
| G | 26 / 26 | 16 / 23 |
| P | 16 / 23 | 21 / 15 |
| G+P | 16 / 23 | 21 / 15 |
| T+C+G | 15 / 17 | 16 / 19 |
| T+C+P | 24 / 17 | 0 / 0 |
| T+C+G+P | 0 / 0 | 0 / 0 |

P reproduces the finger-only swap here as well. Yet G matters
when transferring the tracking loops and powers into A. The
full exchange is the only tested combination on this table that
matches both donor words reciprocally. With three selected signals
the count of transfers is not an independent sample size. Keep
the forced interventions out of the receiver.

All self traces matched native. Full state reproduced the donor
trace from word 2. The earlier words, flat arm and later decisions
were unchanged against self. Input checks and the cached recovery
timing limitation are as in [604fg](state604fg-results.md).

## R05 · pivot at word 9 on 4805360

Keep the original effective frequency in each input. Exchange
only the fitted sampling rate as in 604fg, moving the fixed nominal
sample position from payload start to the start of word 9.
Payload start shifts by −3.207642 samples on original input and
+3.207642 on quiet A. All first nine words remain correct.

| Input | Rate source | Residual timing at word 9, samples | Quality | Payload result |
|---|---|---:|---:|---|
| Original | Self | +1.394814 | 0.287239 | exact 424 |
| Original | Quiet A | +1.723731 | 0.239278 | missing, 360 correct |
| Quiet A | Self | −1.678229 | 0.239278 | missing, 360 correct |
| Quiet A | Original | −2.007156 | 0.287240 | exact 424 |

The nominal position agrees within 1e−9 sample in each pair.
The residual timing still moves by about 0.329 sample. The outcome
still follows rate. Reject a nominal boundary offset alone. Earlier
tracking history and within-word drift are still coupled. Keep
the weak stop and distinguish the operational estimator from
this diagnostic using another recording's rate.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity run the following. Require discrete
outcomes exactly and timing and quality within 0.000001.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B fields604fh.py
python3 -B -m unittest test_fields604fh test_transfer604ff test_masks604fe
~~~

## Next check 604fi

Sindri · P0 I01 / R03. Compare the actual pre-update and post-update
selection trajectories after the 4805682 power swap against the
native donor selections used in 604ff. Replay just the differing
positions for combining, energy and rescoring separately. Require
reproduction of the 25-bit error pattern, earlier words and EOM
296, with self and 4902120 unchanged. Retain the 16-bit and 3-bit
forced failures as separate controls. If the trajectories agree,
check for a direct power use outside the masks before attributing
the discrepancy. For R05, change rate only from word 9 onward with
the exact same entering state and sample anchor. Require reciprocal
outcome flips before attributing the stop to within-word drift.
