# 777 · Where should continuation testing start?

December 31 · Sindri · I25 / R19 · cycle 1. Independent integration
check, separate from the [embedded marker](framing618-results.md)
and [stock capacity](state776-results.md) panels.

In [the native receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp)
find_eom returns the start of a 32-bit sequence. A continuation test
that starts after the block of that first bit might inspect the rest
of a valid message. Test the block of the final marker bit on the
same decoded frames. Neither observation changes release or busy state.

Use two fresh payloads per length, seeds 26124500–509 in length order,
3200S at 428, 429, 430, 431 and 432 bytes. At 432 bytes per block the
outer two lengths are controls. Concatenate a valid 3200S 64-byte
follower with no added silence. Start in clean baseband loopback,
buffered stock with recovery off and at most two reports. No deliberate
embedded marker. Reject accidental earlier markers before decoding.

Record all first and following report identities, exact bytes, clean
and EOM flags, CPU and process memory. On the first message observe
the next two 31-symbol probe fits after each proposed block and the
184-symbol sync fit around the same point. Call continuation only
when both probe fits are at least 0.55 and sync is below 0.30.
Require the observed block to match the transmitted last block
and zero false continuation on exact true ends. Missing or wrong
reports are failures of coverage. Count by input. These are paired
measurements on one stock decode, never new deliveries.

Reserve 26124510–519 for a disjoint check if the choice matters.
Keep the 49 untouched. Do not change stock decisions, enable a guard
or infer safety from clean signals.

## Cycle 2 · paired continuation controls

The first ten valid inputs gave six false continuation flags at
offset 0 and none at offset 31. Use the reserved ten fresh seeds,
again two per length in order. For each seed keep a valid input and
a twin with the same first payload, its serialized EOM and zeros
through the block containing the last EOM bit, then another 40 bytes
and a real terminal marker. Use the same immediate 64-byte follower.
These are deliberately ambiguous application inputs. The original
marker should still be decoded in both. Only the twin physically
continues after that block. Require ten exact first messages, ten
detected embedded prefixes with correct contents, all twenty followers
exact, and zero flag errors under the last-bit rule. Count any
missing report or observation as a coverage failure. Stop after
this test. No first-burst or stock release changes.
