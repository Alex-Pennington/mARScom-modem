# WID 0 SHORT · Noise in gain estimation and block selection

December 23, 2026. Local paired mechanism tests on two selected 45-byte messages with a 360-bit EOM. Stock factor 2 remains the reference. These shadow scores never feed the receiver. No pool results are included.

## Does the wrong word still win without additive noise?

Freeze the original acquisition, clock, frequency correction, sample times, faded waveform and union of candidates on block 6. The four-symbol-radius gain fit and normalized prediction loss use the same grid as [the prior comparison](union479-results.md). Only the noise changes before the audio filter. A positive gap means the strongest incorrect word beats the reference. No ties at the top.

| Payload / fade | Words | Original gap | Reversed noise | Noise removed | Fresh draws with wrong winner |
|---|---:|---:|---:|---:|---:|
|4793027 / 4790011|3,067|+0.005479|+0.006120|−0.098481|6/8|
|4793058 / 4791001|3,042|−0.006783|−0.005542|−0.163493|2/8|

Every original incorrect candidate score matched within 1e−11. The largest absolute difference between a noiseless complex sample and the midpoint of its positive and negative noise versions was 4.31e−15 or less. Both blocks ranked truth first without noise. On 4793027, reversing the noise dropped the original 19-error winner below truth by 0.022926, yet 42 others beat truth and the new winner had 23 errors. The original rival lost to truth on all eight disjoint noise draws for each block. Reject a persistent preference for that specific word. The full list still admits other errors.

## Is noise in the fitted gain sufficient to explain the losses?

Cross two changes. Train with each candidate's template or the known reference. Fit on noisy samples or the same faded samples without additive noise. Always evaluate against the specified test observation. All modes use the same neighboring symbols and guard interval. Reference and clean fits are offline diagnostics. Neither provides the physical channel exactly.

| Training template / observations | 4793027 original words ahead | 4793027 wrong draws | 4793058 wrong draws |
|---|---:|---:|---:|
|Candidate / noisy|58|6/8|2/8|
|Reference / noisy|26|4/8|0/8|
|Candidate / clean|0|2/8|0/8|
|Reference / clean|8|3/8|0/8|

The original control stayed correct in all modes. Removing training noise with candidate-specific templates reversed four of six failed draws on 4793027 and both failures on the control without a new loss. Even clean reference training left three failures on 4793027. Training noise contributes, but test noise or template mismatch can still defeat the score. A reference-based fit is not an upper bound. The independent scoring loop reproduced all 22 per-candidate gaps and counts. These are conditional rankings on two selected lists with shared noise seeds, not end-to-end delivery rates or independent channel trials.

## Practical test and receiver check

Double the radius from four to eight Walsh symbols without using labels. Require an added exact repair, both known repairs retained and no damage on the +8 dB single-path control. The eight-symbol fit kept both repairs and the clean word but added no recovery. On 4793027 only five words remained above truth, yet the winning word still had 19 errors. On 4793164 with fade 4791001 the selected errors rose from 14 to 25 (stock 24). Reject the wider window. The other four selected outcomes were unchanged in error count.

Rebuild acquisition and lists from each of the same 16 noisy inputs. Preserve all receiver gates and check that diagnostic and stock payloads agree. Of eight draws each, stock delivered 0 exact, 2 wrong and 6 missing on 4793027, and 3 exact, 1 wrong and 4 missing on 4793058. Every delivery ended at bit 360. All three exact blocks stayed correct in shadow. Both wrong 4793027 blocks failed the alternate-boundary check. One had truth available with 106 candidates ahead and the other missed by at least five bits. The 4793058 wrong delivery had truth present but four words above it. The shadow refined choice would have changed 17 errors to 18. The probe's incoming errors describe the refined word before recovery. Frozen-list success cannot predict delivery when the rest of the receiver changes.

## Missing endpoints and decision

Instrumenting only the ten missing cases showed two mechanisms. All six 4793027 misses acquired, identified WID 0 and decoded six blocks. Block 6 quality was 0.2065–0.2497, below 0.25, and first-pass and refined bits disagreed. None contained truth even in the union (nearest 3–10 bits away). The shadow choices contained 16–26 errors. Retain the weak-block stop. On the four missing 4793058 cases, acquisition was flagged but zero blocks decoded. Draws 4794002, 4794005 and 4794008 failed the combined WID/interleaver/checksum test. Draw 4794006 passed it. No block 6 score exists in these four cases. The exact early return remains unresolved.

**Next experiment.** Instrument the four zero-block cases plus 4794001 (exact) and 4794003 (wrong) on 4793058/fade 4791001. Log acquisition start relative to the known synthetic preamble, offsets, WID fields, checksum, data start, first-block quality and exact exit reason. Test whether timing alone accounts for lost identification by substituting only the good control's timing in a separate shadow run. Keep frequency, input and all gates fixed. Count newly exposed corrupt payloads before considering a repair. Prioritize verified private study exports on arrival.

## Reproduce

Baseline 072d8b60359e71191cd9bbddd4d057e0db3f4b68, scripts through 169181ddfc43b4c1a0c35f5d1a9aee90d8bf2633. Linux x86_64, Python 3.12.16 with assertions, GCC 14.2.0 C++17 -O2. Synthetic SHORT 9600 samples/s, 300–2700 Hz passband, −75 Hz, −20 ppm, −1 dB SNR referenced to 3000 Hz and 0.5 Hz Gaussian Doppler single path. Fixed noise seed 4790011, reversed and zero before filtering, then common draws 4794001–4794008. Control 4760002 uses its own noise and fade at −3 and +8 dB. No RF or changes to production.

In an empty private working directory with SRC the checkout root, create scratch builds without running prior panels.

```sh
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,one478,four479,cross479,union479,model479,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build(); one478.build(); four479.build(); cross479.build(); union479.build(); model479.build()' "$SRC"
python3 "$PYTHONPATH/noise479.py"
python3 "$PYTHONPATH/fit479.py"
python3 "$PYTHONPATH/eight479.py"
python3 "$PYTHONPATH/rebuild479.py"
python3 "$PYTHONPATH/stop479.py"
```

Noise rows start at −1 and fit rows at 0. Both order views as original, reversed, zero and eight matched draws. Fit pairs follow the table order. Stop rows give acquired, identifier test, EOM, EOM bit and blocks decoded, then optional mode, delay, quality, alternate win and the last six rebuild metrics. Keep outputs private. The two lists were selected on the original noise. No conclusion about fleet performance, effect size in a new population or interoperability follows.
