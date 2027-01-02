# 75 bps: the success gate under strong voice interference (issue 89)

**Stopped early, no repair.** The owner closed issue 89 on 2 January 2027: a fault seen only with
made-up signals stays closed until it shows up in use. The modem is unchanged. This page keeps
what was measured, for whoever reopens it.

## Step 1: reproduced

The ten T5 messages with wrong bits in `results/4415_interference_records.jsonl` were decoded again
with `m75_ber --mode 75L --bytes 450 --snr 10 --voice -25`, built from `72a898d`. All ten gave the
same bit errors and the same verdict.

| Seed | Wrong bits | Reported | Worst block off its path | `unreliable` (limit 0.07) |
|---|---|---|---|---|
| 11052 | 4 | good | 14.7% | 2.9e-6 |
| 11174 | 1 | good | 15.6% | 2.3e-7 |
| 11499 | 12 | good | 14.2% | 9.5e-4 |
| 11524 | 2 | good | 11.5% | 1.7e-2 |
| 11884 | 3 | good | 12.2% | 2.3e-4 |
| 11901 | 1 | good | 10.6% | 7.7e-3 |
| 11951 | 7 | good | 14.5% | 7.4e-4 |
| 11975 | 4 | good | 12.1% | 1.1e-3 |
| 10107 | 34 | not good | 16.9% | 9.3 |
| 11456 | 10 | not good | 10.9% | 4.5 |

In all eight false good messages the decode that was kept is the coherent 75L retry
(`receive_data`), not the normal (RAKE) decode. In four of them (11174, 11499, 11951, 11975) the
normal decode had no wrong bit, and the retry replaced it because it agreed better with itself. The retry is not a sign of a bad message, though: it was also
kept in all 159 right messages below.

## Step 2: partly measured

Seeds 10001-10160 of T5 (160 of the planned 2000) plus the nine other failures above: 159 right
messages, 8 false good, 2 already refused. Per message: `results/m75_gate_t5_partial.csv`.
Each limit was scored on the same decodes. The modem's own limits are 0.07 and 20% (6.5 dB).

| `unreliable` at most | False good left, of 8 | Right messages lost, of 159 |
|---|---|---|
| 0.07 (now) | 8 | 0 |
| 1e-3 | 5 | 0 |
| 1e-5 | 2 | 0 |
| 1e-6 | 1 | 1 |
| 1e-7 | 0 | 1 |

| Worst block off its path, at most | False good left, of 8 | Right messages lost, of 159 |
|---|---|---|
| 17% | 8 | 0 |
| 14% | 4 | 0 |
| 12% | 2 | 6 |
| 11% | 1 | 16 |
| 10.5% | 0 | 23 |

Share of the band cut by the excision (average over the capture): right 0.448-0.488, false good
0.465-0.481. The ranges overlap fully, so this value does not tell them apart.

What this shows, on this small sample:

- The worst-block limit removes all 8 only by refusing 23 of 159 right messages (14%).
- The excision share is of no use as an average over the message.
- `unreliable` is the best candidate. A limit near 1e-7 removes all 8 and refuses 1 of 159.

**This is not enough to change the gate.** The limits were read off the same messages they were
scored on. The 8 false good ones are all that are known from 2000 messages; the 159 right ones are
only the first 160 seeds. No other seeds were tried.

## Not done

- The other 1840 T5 messages (apart from the nine known failures), and the check on other seeds.
- Clean, AWGN, Watterson, 75S, short messages, tones, sweep, FSK and co-channel.
- A limit of 1e-7 for every message would probably refuse many right weak ones: at -9 dB the
  limit of 0.07 already costs right messages (docs/m110a-75bps.md, "Success on every message
  length"). Untested idea: use the tighter limit only when the excision acted
  (`excised_frames` > 0), which leaves messages without interference as they are.
- No gate was built, and there is no unit test. The test over all 99 modes was not run.

## If the screen should show a weak message as weak

The modem would have to report `unreliable` (now only in its log line) with the result, and its
limit, as it does for `block_quality_min_db`. The screen could then mark a message that passes the
gate but lies above a second, tighter limit. That limit has to be measured first, as above.
