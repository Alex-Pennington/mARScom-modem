# 605 · Can two held-out symbol sets protect the last payload word?

December 31 · Sindri · P0 I01 / I20 · cycle 1 · offline simulation.
Freeze before decoding. [Source](https://github.com/Alex-Pennington/mARScom-modem/commit/162be6f3a5a33b6ce56279c62e47843def83d468)
and [earlier unexposed controls](fresh603bn-results.md).

Use stock WID 0 SHORT, factor 2. When the two-path recovery changes
a 40-bit word, compare the selected and incoming refined words using
the [523](order523.py) local channel predictor. Accumulate held-out
squared errors separately on even and odd Walsh symbols. A timing
votes to undo the change only if both sums favor the incoming word
strictly. Require at least two of offsets −1, 0, +1 sample. The folds
share channel and training data and are not independent trials.

Apply only to the last payload-bearing word of a stock, byte-aligned
identified EOM. Rescan the proposed full bitstream and keep stock
unless the first marker remains at precisely the same bit. Never
touch fragments. No truth, seed, transmitter timing or channel
setting is an input to this decision.

## Fixed pilot

Generate 40 inputs in draw order 2. Alternate arm order on shared
audio. Use stream 13 printable payloads, 14 bytes on odd seeds
and 15 on even seeds. The final data word thus carries either eight
marker bits or none. All indices and settings are fixed before scoring.

- Seeds 26123100–26123115, both with and without a local fade. Nominal
  +8 dB, 300–2700 Hz, two equal-power paths 2 ms apart, 0.5 Hz
  Doppler each, +75 Hz offset and +20 ppm. Apply the fade after
  propagation before noise on the nominal third data word, with
  128-sample cosine ramps at the edges. Depth 15 dB on the first
  eight seeds and 18 dB on the next eight. Do not renormalize noise.
- Seeds 26123116–26123119, clean transmitter audio.
- Seeds 26123120–26123123, filtered noise alone as in the pool fixture.

Count exact, wrong and incomplete whole messages and all paired
transitions. Separate calls, replacements and accepted reversals.
Check every endpoint and incomplete byte string. Report thread
CPU per arm, gain and loss pairs, and noise EOMs. No fixed-rate
sensitivity inference from localized dips. Require a new exact
delivery, exposure to a successful stock repair, zero new wrongs,
exact losses, changed endpoints, changed fragments and noise
deliveries. An unexposed comparison is inconclusive. Stop at 40
and do not extend or tune this set.
