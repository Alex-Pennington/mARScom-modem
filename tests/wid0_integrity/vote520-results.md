# WID 0 SHORT · a block regression hidden by a better payload

December 23, 2026. **Keep factor 2. Reject the vote and the unguarded 519 and fallback rules for promotion.** On the same simulated payload, channel and noise as 5153008, reducing SNR from +3.0 to +2.9 dB let the experimental 519 rule replace block 7's 18 errors with 20. Block 6 improved by 11, so counting only total errors or EOM status hides the deterioration. All these signals ended at bit 360. No production change.

## Payload votes

Start at [519](own519-results.md), da577201345a3927dd3613fcdc4e0418514bb9f7. [Invert the encoder](vote520.py) over the binary field and undo the six-bit shift. Across 22 saved blocks all 66,507 original entries re-encoded correctly and reproduced the saved payload error counts. No duplicate payloads within a block. Four exact stock winners needed no comparison. On 18 edits, exclude stock, challenger and the appended synthetic reference. Allow any naturally generated correct word. From the next k distinct payloads in full ridge score order at each neighbor timing, compute the mean of distance to stock minus distance to challenger, using bit Hamming distance. Require positive improvement at both timings in addition to all 519 checks.

| Noise / block | Stock → proposed errors | k = 16 midpoint / previous | 519 |
|---|---:|---:|---|
| 5153008 / 7 | 18 → 20 | +3.375 / +2.250 | veto |
| 5183005 / 8 | 19 → 23 | +0.375 / +0.375 | veto |
| 5156006 / 7 | 0 → 11 | +3.875 / +2.875 | veto |
| 5196006 / 8 | 24 → 16 | +7.375 / +7.375 | accept |
| 5193006 / 8 | 17 → 0 | −1.375 / −2.500 | accept |

The two lists shared 10–16 of 16 voters, median 14.5. The k = 16 vote alone backed all three damaging proposals above. With the existing vetoes retained, it blocked five of 11 exact block repairs (5193006, 5183001, 5186005, 5153008 block 6 and 5143002) while retaining the partial correction. At depths 8 and 32 it blocked four and three exact repairs respectively. Equal weighting of these correlated alternatives fails the preservation test.

## When just two words compete

[Deletion refits](rival520.py) use the original waveform and three gain modes at midpoint and previous-block timing. Delete each of 40 Walsh intervals from the normal equations, keeping the original penalty and denominator fixed. Check the most competitive deletion at each fit against direct reconstruction to 1e−10. Against 16 other paths, the ridge leader changed on 1 / 5 deletions at the two timings on 5153008 block 7 and 11 / 10 on 5183005. It also changed on 5 / 5 for the correct 5193006 repair. A universal stability requirement loses good edits. The reported gap divided by jackknife spread is descriptive only.

[Shortlist audit](rescue520.py) keeps the first 16 including the leader for each timing. On 5153008 block 7, just one alternative ever won after deletion, the correct runner-up. It beat stock by +.017961 on the word-specific native fit with minimum +.008513 across all single omissions. On 5183005, nine different alternatives in the intersection won at least once, and the exact path never won at both timings on the same deletion and model. On 5196006 several alternatives won, including truth. Native comparisons against stock alone allowed multiple wrong alternatives.

[Fallback](fallback520.py) preserves every 519 acceptance. After a native pass and a split between the two unpenalized least-squares (LS) decisions, require the same ridge runner-up, the same top two under LS at both timings and no third winner on any deletion under either model. Require that runner to beat stock under the full native comparison and all evaluation, training and joint omissions. On the 22 development blocks, the only change from 519 was 18 → 0 on 5153008 block 7. Together with the 11 → 0 repair on block 6, this removes all 29 errors. The 24 → 16 partial on 5196006 remains wrong.

## Frozen fallback test

[Freeze dfea4d2](trial520.py) uses the [519 channel matching procedure](trial519.py), choosing two of 160 trajectories for each reference before generating signals. The three references are 5181023 block 6, 5151157 blocks 6–7 and 5181429 block 8. The first six eligible payload seeds and new noise draws are disjoint from development. For each signal use a filtered null with payload seed and stream 1. Columns give payload / fade / noise. Stock, 519 and fallback agreed throughout.

| Seeds | SNR dB | Result |
|---|---:|---|
| 5202019 / 5201003 / 5203001 | −1 | missing |
| 5202232 / 5201072 / 5203002 | 0 | missing |
| 5202480 / 5201253 / 5203003 | 3 | exact |
| 5202481 / 5201303 / 5203004 | 4 | wrong, 13 errors |
| 5202558 / 5201351 / 5203005 | 2 | exact |
| 5202595 / 5201328 / 5203006 | 3 | exact |

**3 exact / 1 wrong / 2 missing** with no gains, losses, new wrongs, block changes or deliveries on six nulls. The fallback never fired. No independent confirmation. Exclude four additional sensitivity cases on payload 5152585 and fade 5151157. At +3 dB fresh noises 5203007 and 5203008 gave 17 → 0 and 15 → 0 errors under both experimental rules. These gains belong to 519 and reuse the same payload and fade.

## The fresh 13-error miss

[Closed-path count](missing520.py) fixes the correct six-bit initial and final state. Enumerate 2²⁰ left and 2²⁰ right partial paths and count sums above the true score within each matching middle state. Check that only one path lies within ±1e−11 times total absolute soft mass of truth, that each pass winner ranks first in its own state and that the regenerated union at width 24 equals the saved set. On 5153008 at +2.9 dB the known word ranked third and second, consistent with direct lists.

On **5203004 block 5** the exact word ranked **3,196,175th on the first pass and 1,753rd on the refined pass** within its starting state. The nearest of 3,070 distinct candidates missed four bits. Both timing predictions and native scoring preferred the same 24-error candidate. Its full native margin over stock was +.009788, but an omission brought it to −.004450 and LS split. The veto preserved 13 errors. For diagnosis only, adding the true word to the list and recomputing the ridge penalty put it at ranks **350 / 331** and native rank **297**. Its native margin against stock was −.032586. Simply expanding the list cannot recover this case with that scoring rule.

## Perturbation and conservative veto

[Inspect the contest](split520.py) on 5153008 block 7. The ridge winner has 20 errors and the runner-up is exact at all three SNRs. Both survive native testing against stock. Positive LS gaps favor the leader. At all three SNRs deleting interval 19 makes the runner win under both fits and both timings.

| SNR dB | LS gap midpoint / previous | Block errors after 519 / fallback | Total errors after 519 / fallback |
|---|---:|---:|---:|
| +2.9 | +.00024304 / +.00011728 | 20 / 20 | 20 / 20 |
| +3.0 | +.00006450 / −.00005892 | 18 / 0 | 18 / 0 |
| +3.1 | −.00011920 / −.00024012 | 18 / 18 | 18 / 18 |

[Guard freeze 472a225](guard520.py) keeps the 519 rule and removes fallback. Veto an accepted edit only if both rankings contain the same leading pair under both fits, no third word wins a single deletion, the runner beats stock on every native check and one common interval deletion makes it win all four comparisons. On the exposed blocks this withheld the +2.9 dB regression and preserved the previous exact repairs. The veto itself can only retain stock. The test requires an exact gain for the combined rule over stock and rejects exact loss, new wrong, block deterioration or a null delivery. A selective veto also needs independent evidence that it fires beneficially before drawing conclusions.

Independent guard controls matched 5201303 block 5 and 5151157 blocks 6–7. All three rules (stock, 519 and guarded 519) had **1 exact / 0 wrong / 3 missing**, zero changes and zero deliveries on four nulls. No eligible block reached the guard. Seeds were 5205033 / 5204039 / 5206001 at +3 dB, 5205195 / 5204082 / 5206002 at +4, 5205372 / 5204309 / 5206003 at +2.9 and 5205411 / 5204266 / 5206004 at +3.1. Only the second signal delivered.

Two further preregistered SNR probes reused the 5153008 input. At +2.8 dB the guard prevented another 18 → 20 regression on block 7, leaving the burst at 18 errors versus 29 stock and 20 for 519. At +3.2 dB both experimental rules removed all 23 block 6 errors and retained the 20 errors on block 7. These correlated observations support a sensitivity diagnosis only. **Keep the veto as a diagnostic.** Neither new rule earned an independent gain.

## Why the refined list missed 5203004

[Training and evaluation swaps](origin520.py) used the [clean overlay](clean519.py) with unchanged native tracking and masks. Verify original capture bytes and reconstruct the refined input to 1e−10. Separate the labels used to choose training bins from noise on those bins and on the four evaluation bins. Each cell gives rank of the known word within its own start state and payload errors of the winning path across all 64 starts.

| Training labels on 5203004 | Observed | Clean training only | Clean evaluation only | Both clean |
|---|---:|---:|---:|---:|
| First pass | 1,753 / 13 | 331 / 17 | 1 / 0 | 1 / 0 |
| Refined | 6,074 / 27 | 432 / 17 | 1 / 0 | 1 / 0 |
| True labels | 322 / 19 | 419 / 17 | 1 / 0 | 1 / 0 |

First-pass and refined errors were 23 and 13. Even correct labels and clean training fail to reach width 24 when evaluation is noisy. The clean evaluation result isolates a sufficient change under fixed tracking. It does not show how to recover the clean observations. On 5153008 at +2.9 dB and 5193006, using native labels and clean evaluation also yielded zero errors. With observed evaluation, true labels and clean training, the 5153008 word ranked first for its own state yet lost to a 20-error path across states.

[Single-interval test](bins520.py) keeps the native first-pass training unchanged. Replacing each interval's two evaluation scores with clean soft values, or zeroing them, gave **0 of 40** rescues each on 5203004. Here rescue means reaching the correct state's top 24. Retaining a single companion bit instead of maximizing over it in each Walsh pair also failed. Ranks using first-pass, refined and known companion values were 1,606,033, 21,825 and 432. On 5193006, fixing first-pass companion bits dropped truth from rank 1 to 1,636. Reject hard conditioning. The contribution of groups of evaluation intervals remains unresolved.

## Reproduction

Use the private fixture and overlay setup from [519](own519-results.md) and its predecessors. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. WID 0 SHORT 360 bits, three preamble frames, sample rate 9600 Hz, −75 Hz, −20 ppm, single Gaussian path with 0.5 Hz two-sigma Doppler, eighth-order 300–2700 Hz filter, SNR referenced to 3000 Hz before filtering. Fixed EOM 360 and [block eligibility](gate516.py). Raw data and builds stay in private scratch. Scripts through ec6f634206d84addc2f64bcf73f907860b83446a. Set PYTHONPATH to the absolute tests/wid0_integrity directory. Run trial520 and guard520 only in a fresh setup. Reuse their captures when already present.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in vote520 rival520 rescue520 fallback520 trial520 split520 missing520 guard520 origin520 bins520
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from rank519 import audit; from own519 import compare; t=(5202481,5201303,5203004,4,5,5); audit(t,5); compare(t,5)'
```

In trial520 the four error counts are stock, fallback twice and 519. In guard520 they are stock, 519 twice and guarded 519. Duplicate columns use the same observations and count once. Across 16 and 10 inputs respectively, stock CPU was 14.666 and 8.819 s, extra list capture CPU 13.745 and 4.103 s, selector thread CPU 6.818 and 3.658 s. Maximum reported child RSS on traced inputs was 134,192 and 133,724 KiB, including inherited allocations. This excludes builds, native overlay capture and attribution. Neither timing nor these small selected probes support a deployment claim.

Script SHA-256 values

```text
8fa6b0ac6f25a53fc345fe99bbcc5a510cd1548176062c5ea9ab065a590f38d3  bins520.py
d1f4524244f06afda04c06f65f00714ea09398d07a1bd31b8a5d6b59d2accf78  fallback520.py
1109e64300944a23f3abc4ecc1c77cff0ec37317f77ab511784d3702ead5d255  guard520.py
544c0dc6a630a1fae435cbdfdb069605655bb6160d47e384f5e3bce1101d56dd  missing520.py
f6616c0771e116cfc5ffee7be3aad7f9ca88721c1bdf097df026eb353b0934f7  origin520.py
a451d56d1e7826b8f690e6ac87ae5b68ee1ac23f2deaec67273096cc804491ef  rescue520.py
920d700360e5e1e59cd26d713f086deae62d9dd8172c9a19a96f5d43bbf95164  rival520.py
c12287c75f520ae61c91036157323bec45ea67d2fc3c48a3a8dbc3b8cf38a9b1  split520.py
f9613bae6ba83ea7c4e38a7b41a9d221dd133b9b919e92119cf3b659f8f016eb  trial520.py
3d67d34cd6c58fbaa48b919b311472ebb060a0df1ec06d3c17ebe7064784f7f2  vote520.py
```

## Handoff

[PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. [#39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) registered ARM64 1797937986617265973-6dc3cc6b7c90 and x86_64 1797937986260701209-0c1c1c0382b5. The controller [reported an x86 start](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-7999086633) and [report routing](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-8008740187). [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) covers the separate replay. No new endpoint receipts or verified private exports available. Priority on receipt remains [pool_gate.py](pool_gate.py) under the [frozen plan](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Check digests and 709 tasks per architecture, 144 shared comparisons, then 20,720 fresh primary pairs excluding smoke, bridge and x86 pilot. Report paired gains, exact losses, newly wrong deliveries, noise controls, CPU, elapsed time and RSS separately from controller reports.

Local diagnostic while awaiting exports. Use the saved 5203004 block 5, 5153008 at +2.9 dB block 7 and 5193006 block 8. Hold first-pass gain and tracking fixed in bins520.py. Test whether pairs of evaluation intervals restore the true path to the refined list. Compare all 780 paired erasures with clean substitutions and check the number and separation of effective pairs. Trace the competing paths’ coded-bit and payload differences. For each recovered path, separate list entry from full-list rank under both timing predictions and native scoring. Use clean observations and known start only for attribution. Test a receiver-only alternative using soft log-sum over the companion bit with noise scale estimated outside the target interval. Require retention of known repairs and exact controls before freezing any survivor for disjoint paired tests. Reject any exact loss, new wrong, worsened block or null delivery. Require a disjoint exact gain. Reserve statistical panels for Sindri.
