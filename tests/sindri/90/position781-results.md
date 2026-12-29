# 781 · Moving the 300S reversal outside the Pi delay range

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6b496180de8f7c05241eb1f119512dfe7fe52de0/SINDRI_BACKLOG.md)

**No delivery gain on this pair.** Frozen replay removed 125 erroneous
payload bits, all from rejected streams. Five exact accepts and three
rejects on both sides. No losses, added errors, wrong passing records,
changes to prior bytes or shifted markers. File decisions matched the
stock stream classifications. This is a separate diagnostic from
[ARM64 #95](report780.md). The two shifts and noise levels are confounded.

| Seed | Shift from 36% | Sigma | Step errors | Ramp errors | Replay errors |
|---|---:|---:|---:|---:|---:|
| 7810101 | −300 ms | 900 | 47 rejected | 53 rejected | 0 |
| 7810102 | +1200 ms | 9000 | 25 rejected | 0 accepted | 0 |

All intact and dip controls accepted exactly without action. The late
step interval in window 4 changed 14 decisions at that horizon and
cleared 25 final errors after decoding continued. The late ramp had two
equivalent trials without changing a bit. An interval is insufficient
evidence for altering acceptance.

## Reproduction

Linux x86_64, Python 3.12, GCC 14.2 and Git with the public histories
available. From the modem research checkout run

```sh
git fetch origin main
git clone https://github.com/Alex-Pennington/greybeard-pi-cluster.git ../cluster781
python3 -B tests/sindri/90/position781.py . ../cluster781
```

[Driver](position781.py) archives modem 8441166, checks four files
against hashes at cluster 18d28ef and appends only the two case
definitions to the temporary job registry. It rebuilds the native
instruments, runs local inputs and applies the pinned verifier to
each. Columns give seed, sigma, shift in samples, signal, stock stream
acceptance, stock, shadow and introduced errors, marker, wrong records,
interval actions, file acceptance and file exactness. Require the
table, all eight markers at 1920 and the stated zero counts.
No claim about timing or other message lengths. Next challenge the
last correction window. The replay checks for a marker before trial
selection, so a genuine marker may coexist with unrepaired late errors.
