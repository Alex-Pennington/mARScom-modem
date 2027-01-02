# 75 bps: the success gate under strong voice interference (issue 89)

Work in progress. The plan, in five lines:

1. Reproduce test T5 with `test/m75/interference_4415.py` and write down the seeds of the false good messages.
2. Record, per message, every value the receiver has, and score each candidate limit on the same decodes.
3. Choose on one set of seeds; check on other seeds, for clean, AWGN, Watterson, 75S, 75L and T5.
4. If a candidate removes the false good messages and keeps the right ones: build it, with a test that fails on the old gate.
5. If none does: say so with the table, and describe the value the modem must report so that the screen can show a weak message as weak.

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
normal decode had no wrong bit, and the retry replaced it because it agreed better with itself.
