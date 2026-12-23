# WID 0 SHORT · whitening helps one delivery and hurts another

December 23, 2026. Keep stock factor 2. The selected +8 dB case 5107032 / 5106103 / 5113003 finally replayed exactly at the original EOM 360. Unrestricted replacement also worsened both historical regressions. Reject it. A restricted alternative never triggered on fresh inputs. The prior four-score rule remains the more useful comparison. These are synthetic offline results only.

## Frozen noise test

[null512.py](null512.py) instruments the existing locked probe and sends independent unit noise through the same bandpass, receiver and sample interpolation. The stock bytes had 34 errors. For blocks 4–6 the noisy and clean samples matched the cache within 1e−11 and their difference matched an independently reconstructed noise component within 1e−10. Fit only on block 4 of 5120001–8. Test on 5120009–12 with the same time windows. These are observations at fixed lock, separate from endpoint nulls.

[white512.py](white512.py) uses a lag-12 complex prediction filter with diagonal loading 0.001, shorter initial rows and identical transforms for templates and data. Held-out RMS correlation over lags 1–12 fell from 0.21588 to 0.16093, 0.21746 to 0.16074 and 0.21718 to 0.16033 respectively. Correlation remained substantial. With the clean scalar gain fixed per Walsh bin as in [the previous test](adjacent511-results.md), the 9, 14 and 20-error rivals all fell behind truth. The closest remaining rival was 0.0006163 below truth in normalized score. Blocks 5 and 6 stayed correct. Two of eight exact controls flipped to 17 and 26 errors at −1 dB (5101117 and 5107175, block 6). The covariance estimate was transferred from the target lock to controls.

## Separating gain, filter response and timing

[model512.py](model512.py) fits three smooth complex gain modes per candidate using a Gaussian 0.5 Hz two-sigma correlation model and an empirical energy penalty. No reference is in the search. Without whitening and at loading 0.1, block 4 had a 14-error winner. At 0.001 the winner had 21 errors and truth was second. One exact control now had 22 errors. [duel512.py](duel512.py) used only the 622 of 2,496 samples with matching filtered templates to fit a common gain for that top pair. The wrong lead grew from 0.0003578 to 0.0033995. Replacing only training noise with clean observations reversed it to −0.0005817. Replacing only evaluation noise reversed it to −0.0261578. Common fitting also favored a 26-error rival over the correct 5107175 word. Reject this tiebreaker.

[response512.py](response512.py) approximates the known synthetic 300–2700 Hz cascade around 1725 Hz on the two-samples-per-chip grid. Removing center group delay alone worsened normalized noiseless fit error on 10/11 blocks. [lag512.py](lag512.py) independently chose a template advance from −2 through +2 samples at 9600 Hz in half steps by maximizing summed strongest Walsh-interior projections. No label selects timing. On block 4 the +1 sample choice reduced clean residual energy fraction from 0.08043 to 0.00746 relative to the original template. Blocks 5 and 6 chose +0.5 and +1.5. With loading 0.001 all three and eight exact controls ranked correctly. These are selected blocks. The known synthetic filter and offset are assumptions that require separate robustness testing.

## Paired endpoint checks

[replay512.py](replay512.py) compares stock bytes, EOM and block traces before replay. The private search input has observed samples, templates, list words and dibits only. Keep the adjacent511 search positions and original stock EOM. Compare the original four-score edits with replacing every probed word by the unique timing-adjusted winner. Payload / fade / noise seeds and payload errors follow.

| Selected at EOM 360 | Stock | Four scores with adjacent checks | Unrestricted |
|---|---:|---:|---:|
|5107032 / 5106103 / 5113003, +8|34|10|0|
|5107189 / 5106089 / 5108004, +8|23|15|19|
|4790011 / 4790011 / 4790011, −1|16|16|21|
|4793197 / 4790011 / 4790011, −1|15|15|21|

Selected CPU totals were 5.84 s stock, 19.33 s native instrumented shadow including list export, plus 5.74 s Python thread time for ten searches. No operational cost claim. The first replay attempt stopped on a Python indexing error. Only corrected complete pairs appear here.

**Restricted test frozen after these regressions.** Only change a split eligible anchor if each of the next two full blocks has a unanimous nonstock edit under adjacent511. Apply those two edits and the timing-adjusted anchor, otherwise keep stock. This deliberately omits isolated four-score repairs. Reject any increased error, new wrong, exact loss or null acceptance. Require a fresh independent exact gain.

| Fresh group | Pairs | Stock exact / wrong / missing | Adjacent511 | Restricted | CPU stock / instrumented (s) |
|---|---:|---|---|---|---|
|Same payload and fade, noises 5124001–4, +8|4|0 / 4 / 0|2 / 2 / 0|0 / 4 / 0|5.14 / 23.04|
|Disjoint signal and null controls|12|3 / 2 / 7|4 / 1 / 7|3 / 2 / 7|16.45 / 21.67|

The restricted rule never activated. No safety inference from zero exposure. The four-score comparison repaired 43 and 25 errors on the first two conditional draws and 11 on disjoint payload 5122057. No observed loss, new wrong or null acceptance in these paired controls. Three signal misses and four null misses in the disjoint group. Four independent fade groups, each with matched +8, +3 and +8 null. Do not pool correlated cases as independent. Choose closest four of 128 disjoint simulated magnitude profiles at blocks 4–6. Triples were 5122009 / 5121098 / 5123001, 5122057 / 5121052 / 5123002, 5122109 / 5121122 / 5123003 and 5122125 / 5121097 / 5123004. No evidence that the fresh four-score gain required extending beyond the anchor.

## Which observation favors whitening?

[trace512.py](trace512.py) and [isolate512.py](isolate512.py) are post hoc. Both disjoint wrongs were single corrupt blocks at EOM 360. Truth was present in both lists. At fixed received-signal timing, wrong words ahead of truth were:

| Case | Advance | Raw | Loading 0.1 | Loading 0.001 |
|---|---:|---:|---:|---:|
|5113003 block 4|1|4|1|0|
|5122009 +8 block 8, 3,070 candidates|1.5|0|0|5|
|5122057 +3 block 6, 3,055 candidates|0.5|0|0|0|

On 5122009 stock had 27 errors. Radius 4 center and mean were correct, radius 12 center and mean chose a five-error word. The strongest whitening chose a 13-error word. Raw and 0.1 favored truth by 0.0001168 and 0.0007529. On 5113003 only 0.001 favored truth, by 0.0006923. On 5122057 all four original votes were correct. Avoid selecting a loading from outcome labels.

**Next action.** Use null512 to capture the 5122009 block 8 lock with fresh training and held-out null seeds, preserving the original grids. Cross both block-specific covariance estimates against both locks. Compare held-out lag correlation and the fixed-lag candidate rankings with the transferred filter and raw scores. Separate covariance transfer error from template mismatch by checking the top rivals on clean evaluation with noisy gain fits fixed. Include 5122057 and the two −1 dB controls before testing any measurable selection rule on new paired signals and nulls. No large local panel. Verified #39 exports take priority.

## Reproduce

Base 68df4ded9d4bb7067a3b805ecb53ba3561ac24f5 through e04063a0c652dc1a2665313cbc4ea2347c2ac353 on sindri/dsp-research. Reuse [the preceding scratch setup](adjacent511-results.md) with auditshift510, adjacent511 and the 18 private grid510 files. No previous panels needed when these exist. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5, assertions on. WID 0 SHORT single Gaussian path, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz two-sigma Doppler, 300–2700 Hz eighth-order edges and SNR relative to 3000 Hz before filtering. From a fresh private working directory with the test directory on PYTHONPATH:

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in null512 white512 model512 duel512 response512 lag512 replay512
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from replay512 import heldout; heldout()'
python3 "$PYTHONPATH/trace512.py"
python3 "$PYTHONPATH/isolate512.py"
```

Use fresh output directories. No raw evidence in Git. No production changes or pool requests.
