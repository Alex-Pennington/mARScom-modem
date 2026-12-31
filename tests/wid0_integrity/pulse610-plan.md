# 610 · SHORT impulsive interference

December 31 · Sindri · P0 I01 / D07 · cycle 1. Test whether isolated
high-energy transients create wrong messages at a valid end marker.
A large local energy spike can dominate the squared Walsh scores.
Compare stock factor 2 with the same receiver after blind time-domain
blanking. No training labels, sample indices or channel metadata in
the blanker. No changes to the decoder or release rules.

Use the 605 payload and preamble, +8 dB, +75 Hz, +20 ppm, draw order 2,
equal-power 0/2 ms, 0.5 Hz Doppler, 300–2700 Hz at 9600 Hz. On seeds
26123900–26123907 pair each ordinary input with a disturbed version.
Inject eight alternating signed impulses, 97 samples apart, beginning
at sample 1664 of the second word before the receive filter. Each
impulse has magnitude 32 times the RMS of the signal-plus-noise
array before filtering. Preserve the noise reference. Add two clean
controls and two noise controls on 26123908–26123911. Alternate arm
order. Count all 20 pairs. This artificial stress has no field
prevalence interpretation.

Use the whole buffered waveform's median absolute amplitude. Zero
samples from four before to 20 after any absolute value above 12
times that median. No tuning. Record changed samples, acquisition,
marker, output class and thread CPU including the scan. Require a
whole-message exact gain on a disturbed case, no introduced or changed
wrong, no exact loss, no changed incomplete bytes or previously found
marker, identical ordinary and clean control deliveries, and no noise
EOM. Reject if an ordinary or clean control activates. Do not promote
on this pilot. Preserve the original output in production.
