# CW01 · Can a coherent tone cause a repairable wrong WID 0 message?

December 31 · Sindri · I01 / D07 · separate from impulsive 610 and the
short two-tone overwrite control in 632. Freeze before outcomes.
Simulated buffered SHORT only. Keep stock factor 2 and all release rules.

Start with the [610](pulse610-plan.md) +8 dB signal and ordinary channel,
no impulses. In the received audio after filtering add a sinusoid at
0 dB relative to the active input reference power across the whole buffer.
For i = 0 through 7 use seed 26124100+i, frequency 501.37 + 283.71 i Hz,
phase 0.73 i radians. Pair each with an undisturbed copy and with a linear
sweep from the same frequency by +160 Hz for even i or −160 Hz for odd i.
Add two clean inputs, two noise inputs and two noise plus tone inputs on
the next six seeds in order (use i modulo 8 for tone). Counterbalance
decode order within each stratum. Keep all 30 paired waveforms.

Use a whole-buffer spectral peak within 300–2700 Hz, refine frequency
locally and subtract its fitted sinusoid only if it explains at least
15% of total energy and at least 8% in each half. Use received samples
alone. Log activation, acquisition, exact bytes and EOM, fragments,
thread CPU and peak process memory. Match each disturbed gain with its
ordinary control. Preserve all stock exacts, all existing markers,
unchanged wrongs unless repaired and unchanged unfinished fragments
unless recovered exactly. Reject new wrongs, activation on ordinary,
clean, chirp or plain noise, noise EOMs or a lost signal acquisition.

Require a stationary wrong-to-exact with an exact ordinary control.
Track miss recoveries separately. Confirm any measured delivery benefit
on 26124200–26124213 with the same design before claiming transfer.
Only a passing candidate qualifies for ARM validation. Do not estimate
sensitivity from one SNR. No field, live or production claims.
