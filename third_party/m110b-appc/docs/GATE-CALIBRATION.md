# Choosing the clean flag's soft-BER limits

Written on 2026-12-25, before the runs it governs: no record of the present receiver on the tuning
set, held-out set 1, or sets 3 and 4 existed. Results go in `RESULTS.md`, "Clean flag". No standard
governs the flag; it is this receiver's own.

## Why

The limits were calibrated on the receiver before the turbo equaliser. On held-out set 2 the present
receiver leaves 5604 exact decodes without the flag, many of them on the soft-BER limit. There is no
CRC in the waveform, so a wrong pass (clean but not exact) is worse than a missing flag.

## Data

| Set | Seeds | Points | Use |
|---|---|---|---|
| tuning | 1-30 | S and L, 4 channels, 3-33 dB in 3 dB steps, 13 200 trials | choose |
| tuning, other interleavers | 1-30 | US, VS, M and VL, the same channels and SNRs, 26 400 trials | choose |
| held-out 1 | 100001-100100 | S and L, 4 channels, 9-33 dB in 6 dB steps, 20 000 trials | choose |
| held-out 2 | 200001-200100 | as held-out 1, 20 000 trials | seen before; check only |
| held-out 3 | 300001-300100 | as held-out 1, 20 000 trials | unseen; confirm |
| held-out 4 | 400001-400100 | all six interleavers, good, moderate and poor, 9-33 dB in 3 dB steps, 81 000 trials | unseen; confirm |

Held-out set 1 stopped being unseen when its first run set the present margin, so it serves the choice.
The other interleavers are in because the flag has one limit per rate for all six, and had no fading
result outside S and L.

## Choice

`tools/calib_soft.py choose` on the three "choose" sets together, for each rate:

1. Every other condition of the flag stays as it is: block SNR, raw BER, EOM, probe signs, erasures.
2. Take the largest limit on the script's grid at which it and every smaller one have no wrong pass.
3. Halve it. That is the margin the first held-out run called for.
4. If the half is under the present limit, keep the present one, unless the present one has a wrong
   pass on these sets: then the half is the limit, although it is stricter.

The grid stops at 0.01, so no limit goes above 0.005 whatever the data allow.

The limits are committed in `src/appc_rx.h` before any trial of sets 3 and 4 is run.

## Acceptance

Each rate stands alone. Its new limit stays only if it has **no wrong pass on held-out sets 2, 3 and 4**,
any interleaver, any channel, AWGN and fading. With one or more, that rate goes back to the present limit
and `RESULTS.md` says why. No third value is tried on this data.

If the present limit has wrong passes there too, that is reported as a defect of the flag, and is not
settled by this procedure.

What a pass shows: no wrong pass in n trials bounds the rate at about 3/n (95 percent), for these simulated
channels and payloads. It is not a zero rate, and says nothing measured about real air.
