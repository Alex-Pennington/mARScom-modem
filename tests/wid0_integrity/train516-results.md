# WID 0 SHORT · when training changes the winner

December 23, 2026. Keep factor 2 and leave the count retry disabled. The native gain fits agreed even on harmful proposals. Removing a training observation detected a regression but also blocked a genuine 20-bit repair. Comparing with the second-ranked word separated these two examples in replay. That comparison was sensitive to the choice of opponent and produced no fresh edit. No promotion.

## Reconstructing the two decisions

[Capture](native516.py) records native correlations, the finger mask, both decoded blocks and soft decisions in private scratch. [Replay](train516.py) uses weights 9 − |lag| within eight intervals, excluding the interval being scored. With first-pass training, all ten original refined soft vectors matched within 1.14 × 10⁻¹³. Each refined block matched the captured list's stock word and the delivered bytes. The comparisons below use payload 5152585, fade 5151157, +3 dB, block 7. Rank triples are stock / best raw alternative / reference, one-based, excluding the appended oracle. The two raw predictions use the midpoint of adjacent block origins and the previous origin advanced by one block.

| Noise | List size | First → refined errors | First ranks | Refined ranks | Midpoint ranks | Previous ranks | Rival errors |
|---|---:|---:|---|---|---|---|---:|
| 5153008 | 3,028 | 23 → 18 | 2042 / 633 / 470 | 1 / 3 / 17 | 7 / 1 / 2 | 8 / 1 / 2 | 20 |
| 5156006 | 2,903 | 21 → 0 | 1515 / 1389 / 1515 | 1 / 179 / 1 | 2 / 1 / 2 | 2 / 1 / 2 | 11 |

Normalize signed bit correlation by absolute soft mass. Refit with the stock or rival dibits, keeping the native fingers fixed. Rival minus stock was +0.000672 / +0.015859 on 5153008 and −0.042819 / −0.040126 on 5156006. Both fits rejected the 11-error rival and both favored the 20-error rival. Reject the proposed disagreement explanation. These local exclusions still use words inferred from the whole block.

[Crossing draws](cross516.py) instead compares the raw winner to truth, using a per-word three-mode ridge fit. The two clean baseband arrays were identical. Sample each draw at the target's absolute coordinates before derotation. The reconstructed clean and noisy blocks agreed within 1e−10. Keep the target timing, frequency, paths, ridge penalty and energy denominator fixed. Positive favors the wrong word. The clean data and transmitted word serve only for attribution.

| Target / advance in samples | Own fit and evaluation | Change fit draw only | Change evaluation draw only | Clean fit, own evaluation |
|---|---:|---:|---:|---:|
| 5153008 / 1.198257 | +0.0007549 | −0.0011453 | −0.0105278 | −0.0012416 |
| 5153008 / 1.422913 | +0.0005808 | −0.0012029 | −0.0105395 | −0.0012272 |
| 5156006 / 1.472219 | +0.0037839 | −0.0046849 | −0.0365234 | −0.0010654 |
| 5156006 / 1.592223 | +0.0046473 | −0.0036729 | −0.0362079 | −0.0004570 |

Changing either input alone reversed all four comparisons. The effect of changing evaluation was larger. This establishes sensitivity on these fixed rivals, without identifying a clean observation available to the receiver.

## Training sensitivity and the first validation

[Remove one interval](omit516.py) from every native training window, renormalize and keep all scoring observations. On 5153008 block 7 the stock-trained sign flipped in 5/40 omissions and the rival-trained sign never flipped. Both remained negative on the 11-error challenger, both historical regressions (16 → 25 and 15 → 21) and the best alternatives on three exact controls. Truth was absent from both historical lists. The first audit stopped on that absence. The corrected audit permits an empty reference rank. All three prior repairs survived every training omission with minimum margins +0.022815 on 5153003 block 6, +0.047856 on 5153008 block 6 and +0.011782 on 5143002 block 8. Deleting evaluation intervals alone would have vetoed two of those repairs.

[First freeze 0daf06f](gate516.py) requires stock EOM 360 and checks blocks 1–8 on nonweak first/refined disagreement with a zero-delay list. Compare stock, the same original-list winner at both predicted timings, that proposal with positive native margins under both training words, and additionally requiring both signs positive under every training omission. Re-encode the recovered word and verify that stock reproduces the delivered bytes. Reject exact loss, new wrong, deterioration of any edited block or a null delivery. Require a disjoint exact gain. Endpoints stay fixed.

- Choose the closest two of 160 simulated magnitude profiles per group using the affected blocks and 0.025 times the remaining squared error. Payload / fade / noise triples at −1 dB around 5151006 block 6 were 5162029 / 5161135 / 5163001 and 5162122 / 5161095 / 5163002. At +3 dB around 5151157 blocks 6–7 they were 5162135 / 5161305 / 5163003 and 5162185 / 5161313 / 5163004. Around 5141021 block 8 at +3 dB they were 5162199 / 5161480 / 5163005 and 5162219 / 5161430 / 5163006.
- Four exact and two missing in every arm. Three eligible blocks kept stock. Zero of six filtered nulls accepted. Nulls use stream 1 of each payload seed. No disjoint gain, loss or new wrong.
- Conditional noise 5163007 on 5152182 / 5151006 at −1 dB stayed exact. On 5152585 / 5151157 at +3 dB, noise 5163008 gave 32 stock errors. Both neighboring rankings and the two-fit rule repaired all 12 + 20 errors. The omission arm repaired block 6 but left 20 errors in block 7. Its starting margins +0.003489 / +0.014194 dropped as low as −0.014214 / −0.001259. Reject omission stability as a requirement. This was one fresh noise draw on a known signal, outside the disjoint count.

[Substitutions](swap516.py) distinguish deleting a sample from changing its training label. For 5163008 block 7 the stock fit flipped on deletion of 0 or 10, both shared labels. Replacing one stock label by its rival instead flipped 18 or 20. On harmful 5153008 block 7 deletions flipped 3, 4, 5, 16 or 20 and rival substitutions flipped 5 or 7. Indices start at zero. Reject a veto on any substitution flip.

## Second validation and why the shortlist matters

[Shared training](shared516.py) keeps both positive native margins against stock. For each comparison with stock or either timing's runner-up, train only on identical dibits. Require local support at each differing symbol and a positive margin. The 5153008 block 7 winner beat stock by +0.052028 but lost to the correct runner-up by 0.001573. The 5163008 repair beat stock and runner-up by +0.007260 and +0.006703. Replaying this rule accepts both 5163008 repairs, all three earlier repairs and 5137003 block 8. It rejects the two historical regressions, the 11-error challenger on 5156006 and a partial 26 → 18 improvement on 5138004 where the correct word was absent. These examples informed development.

[Second freeze 17e4c92](trial516.py) substitutes the shared rule for omission stability. Same rejection and gain requirements. All +3 dB. Closest two of 160 around 5135113 block 8 and 5151157 blocks 6–7. New triples were 5165113 / 5164029 / 5166001, 5165149 / 5164053 / 5166002, 5165207 / 5164179 / 5166003 and 5165290 / 5164182 / 5166004. Four exact in all arms, zero of four matched nulls accepted. Conditional 5166005 on 5136108 / 5135113 was missing. Conditional 5166006 on 5152585 / 5151157 stayed exact. Only 5166002 block 8 and 5166006 block 6 reached scoring. Both chose stock. Zero edits, no disjoint gain or safety evidence on changed words.

| Local work including conditional draws | Stock CPU | Extra list capture CPU | Selector thread CPU |
|---|---:|---:|---:|
| First 14 inputs | 12.641 s | 7.538 s | 3.637 s |
| Second 10 inputs | 9.488 s | 3.097 s | 1.138 s |

These are diagnostic components. Separate correlation capture, builds, reference checks and orchestration are excluded. Child high-water RSS reflected prior parent allocations and cannot establish stand-alone receiver memory. No inference of deployment latency or pool cost.

[Stress test](stress516.py) and [cycle count](cycle516.py) used the first 16 raw candidates per advance. Count A beating B, B beating C and C beating A once per fully supported triple. On 5163008 block 7 the correct winner lost to ranks 3, 5 and 14 at both advances. There were 26 cycles among 546 supported triples at each advance, eight involving the winner. Removing shared training bin 0 or 13 alone reversed the runner-up comparison. The harmful 5153008 winner also showed cycles, three through it at midpoint and one at previous timing. Deleting 7, 14 or 16 alone reversed its runner-up comparison. Reject pairwise wins as a consistent ordering. Freezing the gain on positions shared by the top two restored a single order but chose a 12-error word on 5163008 block 7, a 17-error word on 5153008 block 7 and a 16-error word on 5153003 block 6. Reject replacement by that ranking.

[Gain uncertainty](evidence516.py) assumes circular white noise, a zero-mean complex Gaussian gain prior with covariance equal to noise variance divided by the existing ridge penalty p, and a profiled noise scale. For N observations, normalized fit s and three-column waveform X, score −N log(1−s) − log det(I + XᴴX/p). Direct singular values and projections reproduced the two leaders and the selected score within 1e−8. No winner changed across 14 blocks × two advances. On harmful 5153008 block 7 the midpoint advantage over truth increased from 2.101553 to 2.118448. Reject this determinant correction alone. Filtered receiver noise need not be white.

## Reproduction and handoff

Base ccabf90ae85e3036748f1623321ebc4bb4c4c057 through d809dea61fecad18d6ec6f40915251945acfa423. Use [the prior setup](compare515-results.md) including its private captures, auditshift510, timing514, bypass513 and replay512. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. Synthetic WID 0 SHORT 360 bits, three preamble frames, 9600 Hz, single Gaussian fading path at 0.5 Hz two-sigma Doppler, −75 Hz, −20 ppm, 300–2700 Hz eighth-order edges. SNR referenced to 3000 Hz before filtering. No radio or interoperability inference. From fresh private scratch with the test directory on PYTHONPATH, run in order. Do not regenerate existing private capture directories. No raw data in Git.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in native516 train516 cross516 omit516 gate516 swap516 shared516 trial516 stress516 cycle516 evidence516
do
    python3 "$PYTHONPATH/$name.py"
done
```

**Next diagnostic.** Does the wrong preference come from estimating gain on the same intervals used for scoring, or from correlated evaluation noise? Reuse trace515/private and native516/private. On 5153008, 5156006 and 5163008 block 7, freeze the original top 16 at each neighbor timing. Score each word with a single cross-validated predictive likelihood. Leave out consecutive four-interval groups with one guard on either side, fit the existing three gain modes on the complement and include predictive variance on held-out samples. Check against direct refits. Separate the effect of the guards from the variance term. Compare against unguarded and full-data scores, including rank 5 on 5163008. Check both block 6 repairs, 5153003, 5143002, both historical regressions, the three exact controls and both 5136108 draws. Use references only after selection. Freeze any survivor before disjoint signals and paired nulls. Reject any exact loss, new wrong, block deterioration or null delivery.

**Sindri.** [PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. [Controller confirmation](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) reports registration and queue IDs 1797937986617265973-6dc3cc6b7c90 (ARM64) and 1797937986260701209-0c1c1c0382b5 (x86_64). No newer receipts or private exports available on December 23. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) covers the earlier integrity check only. When both verified task trees arrive, prioritize [pool_gate.py](pool_gate.py) under the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Check 709 tasks per architecture, 144 bridge comparisons, 20,720 fresh primary pairs excluding smoke, bridge and x86 pilot, exact gains and losses, newly wrong deliveries, nulls, CPU, elapsed and RSS. None are independently established by queue confirmation. No new submission.
