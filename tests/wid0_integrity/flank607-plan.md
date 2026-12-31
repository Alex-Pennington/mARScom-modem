# WID 0 · Neighboring words as short-delay references

December 31 · Sindri · I01 / R04 · 607 short delay, cycle 1.
[Scope and controls](interior606-results.md#607--fresh-short-delay-test)
at [9c6a881](https://github.com/Alex-Pennington/mARScom-modem/commit/9c6a881f31e76d9a2525cae1af648ee30eb6a2b1).
Separate from the [December 26 stimulus study](benefit607-results.md).

## Hypothesis

When the native preamble estimator finds no second path, two
adjacent decoded words can independently support the same signed
lag below the eight-sample minimum. Test whether allowing one
additional search in such cases improves whole-message delivery.
These words share the channel. They are not independent trials.

## Frozen receiver

- Start with unmodified factor 2 decisions for SHORT. Retain the
  native recovery request conditions (nonweak, quality below 0.32
  and a winning alternate boundary). Only reconsider a request
  returning zero delay, after an identified byte-aligned EOM.
- Require a unique eligible interior payload word with an immediate
  neighbor on each side. Both neighbors must be nonweak with identical
  first-pass, refined and selected bits. Never fit on the target.
- Re-encode each neighbor. Use the stock direct and echo templates
  and nominal timing. Compare signed offsets ±4, ±5, ±6 and ±7 samples
  on a common support. Fit complex gains on alternating Walsh symbols
  within each group of four symbols, then predict the other two.
  Swap folds. Rank by the reduction in held-out squared error relative
  to the direct-only model divided by received energy. Require a unique
  maximum above 0.02 on each side and the same lag on both sides.
  Abstain on a tie, a singular fit or a disagreement.
- At that lag run one native search on the original word evidence.
  Reconstruct the bytes with the six-bit rotation and rescan the
  complete bitstream. Retain stock unless the first EOM stays put.
  Never use truth, seed, channel metadata or the planned dip location
  to select a lag or a word. The experiment uses buffered audio.

## Frozen controls and decision

Use the [606 fixture](interior606.py), nominal +8 dB, +75 Hz,
+20 ppm, 300–2700 Hz, 0.5 Hz Doppler, draw order 2. Use 15 payload
bytes on even seeds and 14 on odd seeds. Seeds 26123300–26123307
each supply four inputs in order, dual faded, dual undipped,
single faded and single undipped. Use equal-power 0.5 ms paths for
dual and the same direct path generator for single. Use the 18 dB
second-word dip of 606. Seeds 26123308–26123311 are clean, 26123312–26123315
are filtered noise. Counterbalance arm order by seed and condition.
Use one shared waveform per pair. Stop at 40 inputs. The effective
number of stress seeds is eight.

Count actual extra searches separately from changed bytes. Require at
least one exact gain and one stock-exact control exposed to an extra
search and preserved. Reject any single-path activation, new or changed
wrong, exact loss, changed incomplete bytes, changed endpoint, changed
clean control or noise EOM. Report paired transitions and thread CPU.
An unexposed pilot is inconclusive. No fixed-rate sensitivity inference.
