# WID 0 · Is the timing-ramp overwrite a rendering artifact?

December 29 · Sindri · P0 I02/I03 and R04 · [Native observations](recovery603-results.md)

Keep factor 2 and all recovery rules. The original 599 renderer delays
an analytic passband signal by cubic interpolation and removes the
carrier rotation. Cubic amplitude or phase error could change the
recovery decision. Test whether that error is necessary for each of the
three 603 wrong completions. Do not rank or replace a receiver word.

Freeze this small, paired waveform diagnostic before scoring. Reuse
only the affected signs on 6020104 (+ and −) and 6030102 (+) as
selected anchors. The old aggregate counts cannot answer a sample-level
counterfactual. Hold out 29120101 and 29120102, both signs, with no
seed search or retuning. Use [603](recovery603.py) synthesis and
[599](timing599.py) ramp support. Draw 240 bits then Gaussian noise per
NumPy seed, −12 dB sample-domain relative to unpadded direct power,
echo amplitude 0.55 at 10 samples, 9600 Hz, 1800 Hz carrier. Vary only
the noiseless signal. Move its envelope by ±3.6 samples starting two
symbols into payload word 1, rising over 24 symbols and returning over
eight after that word. This is a deliberate stress, not a clock model.

Per seed run unmoved, unmoved with noise 6 dB lower, and noise alone.
Per sign run cubic, Fourier and unmoved plus (cubic minus Fourier).
The last arm isolates the additive difference on the unmoved signal.
It cannot capture an interaction with timing. No repetition of the
pool or 603 panel. Check Fourier samples against direct summation
within 1e-9 absolute and verify unmoved samples outside ramp support.
Require trace on/off identity. Compare observed entry state and target
input, actual recovery calls and first/refined/final errors. Count
payload success only for identified, exact 240-bit EOM and exact bytes.
Retain wrong ends, missing traces, neighbor errors and null accepts.

Require each anchor to reproduce its original stage counts. An exact
refinement replaced by a wrong word under Fourier with the same wrong
bytes and endpoint rules out cubic error as necessary for that case.
Report any change in outcome or payload separately. Require cleaner
controls exact and nulls without EOM. Report fresh pairs separately,
including gains, losses and new wrongs for cubic to Fourier. Arms share
seed, data and noise. This tests a simulator confound only. No receiver
gain, eligibility change or ranking follows. Keep the requirement for
an independent beneficial overwrite before selector work.
