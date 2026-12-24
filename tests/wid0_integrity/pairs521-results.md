# WID 0 SHORT · why a restored path still loses

December 23, 2026. **Reject the soft list expansion for advancement and keep factor 2.** On 5203004 block 5 the correct path was absent. Replacing three Walsh observations could restore it to the list, but every such case still selected a 24-error word under noisy waveform scoring. Filtering a saved list also overstated the value of known symbols. Regenerating both lists introduced stronger rivals. These are synthetic mechanism tests on exposed blocks at EOM 360.

## Which evaluation intervals matter?

[All pairs](pairs521.py) hold the first-pass labels, gain, finger masks and tracking fixed. Change only the two refined soft values for each selected interval to either zero or the clean values at the same tracking state. Count strictly better closed paths in the reference starting state, retaining 24 per state. The table reports how often the reference stays inside that width and how often it ranks first in that state. The reference state is known only for diagnosis.

| Noise / block | Initial rank | Clean pairs retained / first | Erased pairs retained / first |
|---|---:|---:|---:|
| 5203004 / 5 | 1,753 | 0 / 0 | 0 / 0 |
| 5153008 / 7 at +2.9 dB | 2 | 780 / 277 | 771 / 54 |
| 5193006 / 8 | 1 | 780 / 776 | 780 / 343 |

The nine erasure losses on 5153008 all had separation at most 12 intervals. The original waveform ranks at the two neighboring timings and native rank were 2 / 2 / 2 for 5153008 and 1 / 1 / 1 for 5193006. These controls already contained the reference path.

[All triples](triple521.py) on 5203004 found 20 of 9,880 clean substitutions and zero of 9,880 erasures put truth in the refined list. This is the minimum clean substitution count under the fixed fit, following the [single-interval check](bins520.py). All 20 included zero-based interval 38, four spanned 5–12 intervals, and 16 spanned at least 13. The best sets {15,28,38} and {23,28,38} reached rank 11. No successful set reached first place. Check the width-limited calculation against the [independent two-half path count](missing520.py) on boundary examples and the ten highest-ranked successful triples.

[Competing paths](rivals521.py) reconstruct all 1,752 original paths ahead of truth in its own starting state. Direct coded-bit scores match the trellis scores within 1e−10. Median coded and payload distances were 28 and 16 bits. Among the 1,752, **1,689 disagreed with the reference at interval 38**. Both coded bits disagreed for 1,066 paths. Each true bit there received −0.7227% of total absolute soft mass, changing to +0.1600% when clean. A clean swap at 38 alone left 247 paths ahead. For {15,28,38}, nine original rivals stayed ahead and one new rival passed truth. For {23,28,38}, ten original rivals stayed ahead.

Stock had 26 coded and 13 payload errors. The waveform leader had 18 coded and 24 payload errors. The closest payload in the original list had 20 coded and four payload errors. Fewer coded errors can coincide with more payload damage.

## Re-score after admission

[Rebuild each successful refined list](entry521.py) across all 64 starts. Append unique paths to the original union. Keep noisy data for final scoring and recompute the ridge penalty for each new union. The 20 substitutions added 1,035–1,264 paths apiece. Correct-word ranks were 477–531 at the midpoint timing, 447–505 at the previous-block timing and 407–469 with word-specific native gains. All three winners had 18 coded and 24 payload errors throughout. First-pass gain with max-log bit scores gave ranks 1,497–1,598. Scoring whole Walsh bins directly gave 834–915. Neither rescued the payload.

[Perfect label bound](bound521.py) asks how many competitors retain their advantage if matching the true dibit is mandatory at selected positions. Keep observation scores fixed. Among the original competitors in the true state, even the best single interval leaves 63 ahead, beyond width 24. In the original list with truth added, 405 distinct paths beat truth on at least one of the three scores. Among 780 pairs, 22 permit admission to the refined list and only {27,38} and {29,38} also eliminate every stronger original rival across all three rankings. This bound applies to fixed competitors. It does not predict performance after refilling each list.

[Regenerate both passes](force521.py) with a penalty for violating a forced coded bit larger than all other contributions combined. Verify every generated path respects the constraint. Merge the compatible original words with the regenerated words. Keep measurements fixed and re-score the resulting union. Truth entered through the refined pass only in each test.

| Perfect dibits | Compatible old / rebuilt total | Truth rank midpoint / previous / native | Winner payload errors in the same order |
|---|---:|---:|---:|
| 27, 38 | 5 / 3,060 | 63 / 63 / 38 | 24 / 24 / 24 |
| 29, 38 | 6 / 3,064 | 78 / 70 / 54 | 24 / 24 / 24 |
| 15, 28, 38 | 1 / 3,053 | 38 / 38 / 27 | 27 / 27 / 16 |
| 23, 28, 38 | 0 / 3,055 | 46 / 44 / 28 | 18 / 18 / 23 |

Even perfect local labels fail to select the correct word in these four reconstructed searches. The next diagnostic must account for the new competitors.

## Receiver-only alternative

[Soft companion-bit scoring](soft521.py) estimates a scale for each interval from the median squared magnitude of active fingers' three bins outside the first-pass decision across the other 39 intervals, divided by twice log(2). This approximates half the complex noise power. Finger overlap, signal leakage and label errors can bias it. Replace each max over a companion bit with the scaled log of the sum of its two exponentials. Cross-check against direct shifted probability sums. Preserve score units, append unique new paths and apply the [520 guard](guard520.py) with the original factor-2 stock word.

Across the 22 prior blocks plus the +2.9 dB regression and 5203004, the nominal method added 10,023 paths. It retained all 11 exact repairs, the 24 → 16 partial correction, five exact stock controls and the veto on the +2.9 dB regression. It produced **zero additional exact repairs**. On 5203004 the true state rank was 1,344 / 1,673 / 3,430 at half / nominal / twice the estimated scale. All missed width 24. The 519 veto retained stock at 13 errors. The triple and perfect-label experiments use simulation truth and cannot serve as receiver rules. No candidate earned disjoint validation.

## Reproduction and handoff

Start with [520](vote520-results.md) at 2ef63e7ecd6a1a381518c9d3441bb30aa8a09b06 and its private trace515, native516 and clean519 captures. Use the same channel profile, compiler and fixture preparation. Primary diagnostic payload / fade / noise was 5202481 / 5201303 / 5203004 at +4 dB. Controls were 5152585 / 5151157 / 5153008 at +2.9 dB and 5192291 / 5191425 / 5193006 at +3 dB. WID 0 SHORT, 360 bits, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, single Gaussian path at 0.5 Hz two-sigma Doppler, eighth-order 300–2700 Hz filter. SNR referenced to 3000 Hz before filtering. Linux x86_64, Python 3.12.16, NumPy 2.3.5. Only cached observations were needed. Set PYTHONPATH to the absolute tests/wid0_integrity directory. Scripts verified through 9d71908a1b8534541df7886a62a36d51c6193f6a.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in pairs521 triple521 rivals521 entry521 soft521 bound521 force521
do
    python3 "$PYTHONPATH/$name.py"
done
```

During development the soft diagnostic printed the rejected comparator's error count on the pair-veto row. The saved script uses stock on every veto. A targeted recheck confirmed 18 retained errors on 5153008 at +2.9 dB. This reporting correction leaves the selector decision intact.

Script SHA-256 values

```text
8caabd419dfc81af03146811f7bb4a24fa85fb4f017c5b982962513e1d738d30  bound521.py
f000eb29ab5ef320877e0600654e19c8a82e82a443af6d9bebe9acd6e6cb8623  entry521.py
db68405dd7d1979d681d0d7f0f98d7810a8596da4d2c4bd018de17075421c702  force521.py
fd556cc7468c5d5fcfdf669c8ab168c4508f42fb0f43681b4a4de820c07f8e72  pairs521.py
13526399344af7b4edbad24a1b68d79c6f813f98515bb46144fc5e3929a769d7  rivals521.py
64a7745f5f2cc2bf843a2cc00f48f83b5076f588f924d5b3ddef6e0a8f35d24a  soft521.py
d843c13c64d276ec9d4222bbfea2bc765fcd42e90c8bdcc14c6ef54db623124e  triple521.py
```

**Pool evidence.** The [registration record](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) lists ARM64 1797937986617265973-6dc3cc6b7c90 and x86_64 1797937986260701209-0c1c1c0382b5. The controller [reported x86 starting](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-7999086633) and [directed end reporting to #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-8008740187). The 25 receipts per architecture in [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) cover the earlier replay. Endpoint receipts and private exports are still pending. On receipt run [pool_gate.py](pool_gate.py) against the verified directories under the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Check 709 tasks and digest per target, 144 shared comparisons, 20,720 fresh primary pairs excluding smoke, bridge and x86 pilot, gains, losses, new wrongs, nulls, CPU, elapsed and RSS.

**Next experiment.** Use force521.py to reconstruct the four constrained lists for 5203004 block 5. Keep each list fixed and compare the correct path with the newly admitted winners. For both neighbor timings, cross clean and noisy waveform training with clean and noisy evaluation on disjoint Walsh intervals. Start with four contiguous folds of ten intervals and a one-interval guard. Rotate boundaries by five and include partial edge folds. Use the stored clean channel at the same tracked sample positions after verifying alignment. Measure ranks, residual margins and per-interval contributions against the strongest rivals. Compare with 5153008 at +2.9 dB block 7 and 5193006 block 8 on their original lists. Determine whether clean evaluation alone restores the lead or whether gain fitting or model error persists. Keep true labels and clean samples confined to diagnosis. Test any receiver-only alternative on known repairs and exact controls, then freeze survivors for disjoint paired tests. Require an exact gain and reject exact loss, newly wrong delivery, worsened block or null acceptance. Reserve large panels for Sindri.
