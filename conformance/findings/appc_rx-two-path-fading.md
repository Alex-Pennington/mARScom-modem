# appc_rx fails on two-path fading at 9600 bps

Plan Step 4 failure cause. Affects the Appendix C Poor rows (110B and 110D, 3200 to 9600 bps
as far as measured here: 9600 measured, others not).

## Symptom

`run_line.py 110B-C-9600VL-poor --seconds 60`: `appc_rx` finds the burst (504 frames, 497
probes, 0 slips, no erased blocks) but the data is wrong from the first block: BER 0.50 in every
block, 72576 bytes delivered for 72000 sent, `eom` false.

## Experiments (9600VL, 72000 bytes, m110d_chan seed 1, 40 dB unless stated)

| # | Change | Result |
|---|---|---|
| 1 | AWGN 33 dB | 0 errors, EOM |
| 2 | Two paths 2 ms, static, 40 dB | 0 errors, EOM |
| 3 | One path, 1 Hz fading | 0 errors, EOM |
| 4 | Two paths 2 ms, 0.01 Hz | 0 errors, EOM |
| 5 | Two paths 2 ms, 0.1 Hz | BER 0.16, EOM found |
| 6 | Two paths 2 ms, 1 Hz | BER 0.50, no EOM, +576 bytes |
| 7 | Two paths 2 ms, 1 Hz, no noise | BER 0.34, no EOM |
| 8 | Two paths 2 ms, 1 Hz, 33 dB (the row) | BER 0.50 |

Noise is not the cause (6 against 7). Time-varying multipath through 2 ms is. The simulator
output is unclipped (`clipped=0`) and the runner passes appc_rx a WAV at 9600 Hz with no front end.

## Prior results in the repo

`third_party/m110b-appc/docs/RESULTS.md` ("Roughly..." and "Known misses") says 8000 and 9600
"fall well short on moderate and poor (32- and 64-QAM through 2 ms of spread with 1 Hz of
Doppler)" and that `INTEGRATION.md` lists the same limitation. So this is a known modem shortfall,
reproduced here through m110d_chan. The row needs 31 to 33 dB; the repo has no 9600 poor result
at BER 1e-5.

## Reproduce

    run_line.py 110B-C-9600VL-poor --seconds 60
