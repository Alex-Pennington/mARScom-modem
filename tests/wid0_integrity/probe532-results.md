# WID 0 SHORT · Damage on both sides of a weak block

December 24, 2026. **Keep stock factor 2.** Two paired repairs worked in diagnostic replays. Neither frozen test produced an independent exact gain. The principal failure was a natural EOM exposing a different damaged block. Do not enable pending recovery, marker restoration or any delay change.

## Frozen results

Started at [e61f579](https://github.com/Alex-Pennington/mARScom-modem/commit/e61f579fb09ae501d73b26b9d845d27ae39ac043). [probe532.py](probe532.py) keeps the original delay floor. For missing delay it checks the strongest eligible preamble peak, four positive shared and four positive training-only gains and agreement on the rounded lag. [verify532.py](verify532.py) limits changes to complete delivered blocks at quality [0.25, 0.32) with alternate boundary selected. The unedited expanded parent must beat the refined and forced native words at all three timings. Replay must preserve every other payload bit and the endpoint.

| Paired test | Stock exact / wrong / missing | Candidate | Decision |
| --- | ---: | ---: | --- |
| Ten exposed checks | 5 / 2 / 3 | 6 / 1 / 3 | Fitted and measured three-word tests each fix 5311203 |
| [Ten fresh, frozen at 27474a6](https://github.com/Alex-Pennington/mARScom-modem/commit/27474a6503a8fb3e63e1404c9127372790adda0c) | 5 / 0 / 5 | 5 / 0 / 5 | No edits across either delay or list size |
| [Six different weak-stop inputs, frozen at 25cdeac](https://github.com/Alex-Pennington/mARScom-modem/commit/25cdeac2fba7e23daceee5fb01519e100c2fe69e) | 0 / 0 / 6 | 0 / 0 / 6 | No qualifying native secondary |

Missing includes one null per fresh test. No new wrongs, exact losses, worsened delivered blocks, changed neighbors or noise deliveries in either frozen test. No activation means no estimate of safety conditional on an edit.

- On 5311203 the unedited parent removed 22 errors at block 3, preserved block 4 and delivered all 256 bits. Minimum advantages over the two comparators were 18.734 and 21.368 per thousand at −10 fitted and −11 measured samples. The broader vote vetoed −10 and allowed −11. Stock remained exact on 4806902 and eight bits wrong on 5270602. Independent Python checks against native guards and scores differed by at most 3.89e−15 using the same template data.
- The first fresh test used eight duals and a single, all acquired and identified. Four duals were missing. The parent tied an existing word on 5320603 and the preamble rejected 5320607. The null did not acquire.
- [faster532.py](faster532.py) reuses segment inner products in both searches and directly recomputes close scores. Guard values, proposals and prediction scores matched exactly on three active traces plus two controls. Auxiliary search CPU fell from 2,339 to 301 ms on 5311203 (four searches), 1,163 to 177 ms on 5320602 and 2,209 to 182 ms on 5320603 (two each). Maximum process peak RSS across those comparisons was 7,532 vs 7,528 KiB. Single observations, excluding parser replay. These are local costs.

## What the parser exposed

All results below concerning repairs are post-hoc. Block numbers start at zero. [joint532.py](joint532.py) substitutes synthetic truth solely to locate failures. No marker is inserted. For 5320602 the prefix had 19 wrong bits in block 5, then block 6 stopped with 20 refined errors. Accepting that refined word exposed 39 errors. Supplying truth only at 6 exposed 19. Fixing only 5 left EOM missing. Both together delivered all 440 bits. On 5320604 accepting the refined word gave 432 exact bits, whereas on 5320605 and 5320606 it exposed 16 and 19 errors respectively.

Neither correct 5320602 word appeared among the 3,073 ranking entries at either lag. The best eight parents missed each by at least 13 bits. [project532.py](project532.py) instead fits quadratic complex gains on the common component of the four Walsh alternatives, generates 24 closed paths per state per timing, and scores the composite waveform. This admitted both correct words at −10. [smooth532.py](smooth532.py) compares local and whole-block gain predictions leaving out one guarded Walsh interval at a time. Candidate generation still sees the full observation. On block 5 the late timing picked wrong words under both models.

[regret532.py](regret532.py) minimizes the largest deficit from any of six predictive winners. It requires a projected leader, positive scores and a strict win over both passes and any native recovery everywhere. [pair532.py](pair532.py) replays receiver-derived words at selected positions. These decisions still need independent tests.

| Diagnostic | Natural parser result | Timings where both predictors ranked the chosen word first |
| --- | --- | --- |
| 5320602 blocks 5 and 6 at −10 | Exact 440 | 2 and 3 |
| Same two blocks at −11 | 18 wrong in block 5 | 0 and 3 |
| 5320606 block 1 at +11 | 25 wrong in 248 | 0 |
| 5310201 block 1 at +10 | Exact 160 | 3 |
| 5310204 block 3 at +9 | 23 wrong in block 4 of 384 | 2 |

Reject minimax selection alone. Even a strict win against both passes can produce a new wrong delivery. [suffix532.py](suffix532.py) compared the parser with and without tracing. Only 5310204 block 4 disagreed outside the chosen positions in these traced examples. Its first, refined and recovered words had 26, 29 and 23 errors. [following532.py](following532.py) compared those three words and projected leaders. The proposed correction won all six comparisons by at least 12.79 per thousand. Paired replay repaired all 384 bits and preserved the endpoint and all other bits. This narrower comparison omitted the expanded shortlist.

[guard532.py](guard532.py) tested a separate conservative rule on missing frames with native delay. Require both preamble checks, short-block disagreement below 0.25, unanimous prefix, strict predictive wins over the passes, joint leadership at two or more timings and agreement outside the edited block through natural EOM. It accepted the exposed 5310201 repair, withheld 5310204 on downstream disagreement, 5320606 on prediction, 5311209 on preamble and 5320602 on absent native delay. All four fresh duals acquired and passed WID but stopped with no delay. The single and null acquired but failed WID. Do not extend these screens.

## Can the preamble distinguish a delayed path from pulse shape?

On the four fresh duals the strongest subthreshold peaks lay at −26, +22, −9 and −27 samples. Only 5321203 passed the original fold checks. [scan532.py](scan532.py) instead selected from all integer lags with absolute value 8–31. Every quarter trained the lag and per-frame clock separately with a 32-sample guard. Even the known single 5310209 selected +8 in all four folds, gaining 0.148, 0.317, 6.553 and 4.824 per thousand of total energy. That falsifies the assumption that agreement and positive gains alone prove a reflection. Including shorter lags moved this single to −3 or −4, but also split 5320602 between −10 and −4.

[nuisance532.py](nuisance532.py) included copies at ±4 samples in both the direct and extended models. That rejected both single-path examples 5310209 and 5302207. On 5320602 it selected −11 four times, the delay that left 18 wrong bits. On 5311203 the folds disagreed. Reject this model as a stand-alone spacing selector. Passband distortion as the cause remains a hypothesis.

**Next bounded test.** On the cached preambles for 5310209, 5302207, 5311203, 5320602, 5320603 and 5321201–04, compare a pulse convolved with the simulated passband against the nominal pulse. Use the known filter only as a diagnostic upper bound. Separately choose among fixed passband templates on training chips alone. Use identical support, guard and timing ranges for both path models, keeping candidate lag signed and independent of payload. Require both singles to reject, retain the −10 repairs and check whether the wrong −11 competitor remains. Log held-out residuals per quarter. If this fails, localize the bias using a matched single-path synthetic control with and without filtering, holding noise, timing and payload fixed. Before considering any release, check both neighboring blocks, preserve 4806902, refuse the 5270602 false secondary and freeze disjoint controls. No local panel expansion.

## Sindri evidence

[PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. [Issue #39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) reports ARM64 1797937986617265974-5b62a1cffd6c and x86 1797937986260701216-dab1de69df6b, each 709/709 accepted. The controller reports 59/144 shared discrepancies, including 32 outcome changes, 18.30/7.15 CPU hours, 28/54 minutes elapsed and 27.4/22.6 MiB peak task RSS. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains complete with 25 tasks per target.

Recounting the published cells against the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) gives 10,368 + 10,352 = 20,720 primary pairs after excluding smoke, bridge and x86 pilot. The earlier L candidate gained 62/46 exact deliveries and lost 1/0. The one ARM loss is also the newly wrong delivery. No noise deliveries in 192. Keep L rejected. Aggregate arithmetic does not verify individual receipts. Private exports unavailable. Verify digests, run pool_gate.py and payload_audit.py, reconcile shared differences and inspect the ARM loss before further pool inference.

## Reproduction

Use the [531 checkpoint instructions](native531-results.md#scope-pool-and-reproduction) with source cfe6fb9130ac96556e3358390fef26f396f9be6f and the research tests/wid0_integrity directory on PYTHONPATH. Reuse private captures and builds. If rebuilding from scratch, build marker530 before lag531. Linux x86_64 AMD EPYC 9V74, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off, -pthread for the probes, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. WID 0 SHORT at 9,600 samples/s, −3 dB relative to 3 kHz, 0.5 Hz Doppler and paired ±75 Hz and ±20 ppm. [screen532.py](screen532.py) selects eight duals using only 512 channel envelopes and duration. Delays 0.5/1 ms, delayed powers −6/0/+6 dB and 300–2700, 450–2550 or 300–2350 Hz. The other selection uses 192 disjoint envelopes, four 1 ms equal-power duals and 450–2550 Hz. Both include separate single and null controls. No raw samples, labels, trace files or binaries in Git.

Run these once in clean private scratch after the prerequisites. Skip completed stages when resuming. Keep partial captures separate.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python3 -c 'import marker530 as m; (m.dest/"probe").exists() or m.build()'
python3 "$PYTHONPATH/probe532.py"
python3 "$PYTHONPATH/cache532.py"
python3 "$PYTHONPATH/verify532.py" check
python3 "$PYTHONPATH/verify532.py" fresh
python3 "$PYTHONPATH/faster532.py"
python3 -c 'from faster532 import compare; compare(5320602); compare(5320603)'
python3 "$PYTHONPATH/joint532.py"
python3 "$PYTHONPATH/project532.py"
python3 "$PYTHONPATH/smooth532.py"
python3 -c 'from stop531 import diagnose; diagnose(5320606)'
python3 "$PYTHONPATH/stop532.py"
python3 "$PYTHONPATH/regret532.py"
python3 "$PYTHONPATH/pair532.py"
python3 "$PYTHONPATH/suffix532.py"
python3 "$PYTHONPATH/guard532.py" check
python3 "$PYTHONPATH/guard532.py" fresh
python3 "$PYTHONPATH/following532.py"
python3 -c 'from delay531 import profile; [profile(s) for s in range(5321201,5321205)]'
python3 "$PYTHONPATH/scan532.py"
python3 "$PYTHONPATH/nuisance532.py"
```
