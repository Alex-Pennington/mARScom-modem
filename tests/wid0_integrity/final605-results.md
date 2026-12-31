# 605 · No delivery change from checking the last payload word

December 31 · Sindri · P0 I01 / I20 · cycle 1 · preliminary offline.
[Preregistered plan](https://github.com/Alex-Pennington/mARScom-modem/blob/f39011a787ff8f6357643f7fd77858831f691cc4/tests/wid0_integrity/final605-plan.md) · [driver](final605.py) · [tests](test_final605.py)

**Park this rule.** Both arms gave 33/36 exact messages (91.67%),
zero wrong, three incomplete. No gains, losses, wrongs prevented,
new wrongs or changes to incomplete bytes or endpoints. Neither arm
found a marker in four filtered noise inputs. Zero discordant
deliveries give no evidence of superiority. One successful final
repair was protected. No harmful completed final edit was exposed.

| Condition | Paired messages | Both exact | Both incomplete | Calls / replacements per arm | Thread CPU s, stock / trial |
|---|---:|---:|---:|---:|---:|
| 15 dB dip | 8 | 8 | 0 | 1 / 0 | 3.334 / 3.343 |
| 18 dB dip | 8 | 5 | 3 | 4 / 3 | 4.315 / 4.313 |
| Same seeds without dip | 16 | 16 | 0 | 0 / 0 | 6.021 / 5.856 |
| Clean | 4 | 4 | 0 | 0 / 0 | 1.323 / 1.285 |
| Noise only | 4 | — | 4 | 0 / 0 | 1.600 / 1.601 |

40 distinct waveform hashes, 24 seeds, shared inputs within pairs.
Instrumented thread CPU totaled 16.593 vs 16.398 s (−1.17% in one
pass). Timing is descriptive. The two signal conditions on each
faded seed are correlated. Nominal +8 dB with a local fade gives
no fixed-rate sensitivity estimate. No production change or ARM request.

## Why the rule stayed idle

Only 26123110 had a complete stock edit in the last data word.
The incoming payload differed, and stock made it exact. One of
three timing offsets supported reversal. No reversal qualified.
This was a full 40-bit payload word. Specificity on a word sharing
the marker remains unknown. Reopen only with independent harmful
exposure and successful partial repairs, without tuning on these seeds.

Compare the returned incomplete bytes to the transmitted payload
and marker after both arms finish. In 26123111 and 26123113 the
first 80 bits matched. The third word held 23 and 18 wrong payload
bits plus 3 and 5 wrong bits in the first marker byte respectively.
The other 24 marker bits matched. Forcing the marker alone would
still leave both payloads wrong. In 26123115 only 10 correct bytes
were available, eight bytes short of payload plus marker. No marker
or fragment relaxation is justified. Track split markers under I02.

## Where the prior locked receiver changed a delivery

[Position check](locate605.py) on the [verified #39 primary pairs](lineage603-results.md)
classifies 109 exact discordances by every changed payload byte,
grouped in five-byte words. These are historical L results, separate
from the new pilot. Both endpoints must equal the reference length.

| Native target | First only gains | Interior only, one word | Last only gains | Multiple words gains | Exact losses |
|---|---:|---:|---:|---:|---:|
| ARM64 | 12 | 48 | 2 | 0 | 1 interior |
| x86_64 | 5 | 32 | 6 | 3 | 0 |

80/108 gains and the sole exact loss involved a single interior
word. There are more interior positions in longer messages. This
is a count of affected messages, not a rate per word. These
differences do not establish that a different receiver could
select the beneficial changes. #39 remains rejected.

## Reproduction

Linux x86_64, Python 3.12.16, GCC 14.2.0 with static C++17 libraries.
From the root of this revision, use an empty private directory.
Rebuilding from source produced identical headers, fixture and executable.
Require the table counts, unchanged endpoints and fragments, and
one exposed final edit with one vote. CPU times vary by machine.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/final605.py" order523 result
python3 -B -m unittest test_final605
~~~

The optional historical position check requires the original verified
private export directory. It reads the pinned manifest and 20,720
planned primary pairs without generating signals.

~~~sh
python3 -B "$PYTHONPATH/locate605.py" "$EXPORT_ROOT"
~~~

## 606 · Frozen next check

Sindri owns P0 I01 / I20. Test a single full interior replacement
on fresh whole messages, cycle 1. Keep the same two prediction
subsets. Require both to favor the incoming refined word at nominal
timing and at least one adjacent offset. Require exactly one stock
replacement in the message, a noninitial word strictly before the
last payload word and a valid byte-aligned stock EOM. Rescan after
the proposed edit and keep stock unless the first marker is unchanged.
No truth, length setting or channel metadata enters selection.

Use the 605 design with disjoint seeds 26123200–26123223. Move
the dip to the second word, 18 dB throughout the faded cases with
the same ramps. Path spacing is 0.5 ms for the first eight seeds,
2 ms thereafter. Keep matched undipped, clean and noise controls,
arm order, lengths, draw order and other parameters fixed. Stop at
40 pairs. Require a fresh exact gain and preservation of at least
one exposed successful repair. Reject any exact loss, new or changed
wrong, changed endpoint, changed incomplete bytes or noise EOM.
Report exposure, CPU, and all transitions. No enlargement or tuning.
