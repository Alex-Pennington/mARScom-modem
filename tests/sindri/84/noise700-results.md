# 700 · Filtering shifts the 150L sign errors

December 28 · Sindri · P0 I15 · Preliminary x86_64 diagnostic · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7b99fbb441dea881f746a58f1b543f20c947a744/SINDRI_BACKLOG.md)

**Reject both rules.** A second bandpass fixed 14 missed detections but
introduced nine others. Combining scores fitted every retained label and
still would have reversed six valid messages on two fresh payloads.
No change to the decoder, production settings or Pi workload.

## Noise and sign

[Noise test](noise700.py) repeats only the [699](direction699-results.md)
score on 146 saved arms, excluding 680. Keep the same sample locations,
offset-four gate, minimum pooled real component 0.3711275 and imaginary
difference below 0.70. Apply a centered 257-tap Hamming FIR at 300–3300 Hz
to the scoring copy only. On the four 681 and 682 sustained-step payloads,
keep gain, step, timing and pre-noise samples fixed within payload.
The clean real scores were 0.8572–0.8735. At +3 and +6 dB the eight
unfiltered scores fell to 0.1206–0.3370. Filtering raised them to
0.7211–0.7980. The normalized score depends on noise even at fixed sign.

| Native outcome | Flagged both | Raw only | Filtered only | Neither |
|---|---:|---:|---:|---:|
| Wrong explicit 100-byte ending | 25 | 9 | 14 | 0 |
| Exact 300 bytes | 4 | 0 | 0 | 94 |

The nine new misses were two 696 sustained0, one 697 sustained+5 and
six sustained 698 dips. Both tests still flagged four exact 699 splits.

## Disjoint challenge

[Exploratory combination](union700.py) uses the sum of the absolute
imaginary components to avoid cancellation. Flag offset four if either
copy passes both numerical cuts above with this substitution. On 156
saved arms including 680 this flags 52/52 wrong and 0/104 exact.
These labels informed the choice.

Change the phase transition from 32 to 64 samples on 7000101 and
7000102, with intact, sustained, alternating and successive same-sense
turns as in 699. Each payload carries a deliberate inverse marker.
Both intact controls delivered exactly and neither was flagged.
Both sustained streams passed two blocks before finish, ending at 100
of 300 bytes with explicit EOM. Both were flagged. All eight split
messages delivered exactly, but the rule flagged four alternating and
two same-sense splits. Reversing those six in isolated replay damaged
685 or 686 of the first 686 bits. Opposite-sign replay corrected the
two sustained prefixes only. No full recovery or field rate follows.
The scores use known join timing. I16 missing-marker LAST is separate.

## Reproduce

Reuse [699 scratch and tools](direction699-results.md#reproduce)
including its nine positional paths. From the modem root, with the
same absolute scratch variable d and tools path p, run once.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
set -- "$d/noisy" "$d/edge" "$d/notch" "$d/signed" "$d/angle" "$d/shape" "$d/timing" "$d/held" "$d/turns"
python3 -B "$p/noise700.py" "$@" > "$d/n700"
set -- "$d/split" "$@"
python3 -B "$p/union700.py" saved "$@" > "$d/s700"
python3 -B "$p/union700.py" fresh "$d/r652/stock" "$d/state" "$d/slow" > "$d/f700"
python3 -B "$p/check700.py" "$d/n700" "$d/s700" "$d/f700" "$d/slow" "$@"
```

[Independent check](check700.py) uses a separate FFT, verifies paired
bytes, passes, sequence ends, fresh payload separation and decisions.
Tolerances are 5.1e−7 and 5.1e−8 for six and seven decimal places.
Rows give panel, exact flag, switch flag(s) and count. Next compare
the whole phase transition with adjacent interior samples rather than
select another threshold at the center. Require zero false endings,
wrong releases, extensions and exact losses.
