# WID 0 SHORT · Can the receiver find two damaged blocks on its own?

December 24, 2026. **Keep factor 2.** The receiver located and repaired both damaged blocks on 5271201. It also repaired the single damaged block on 5271202. These cases shared fade and noise. Only one more payload on the same fade and noise became exact in validation. No independent gain. Do not promote the rule.

## Receiver-only scan

Starting at [527](fold527-results.md), [blind528.py](blind528.py) froze at 5584381ccef68d1f011dd7201862f8a1370e23d1. Compare against factor 2 on identical hashed audio. Require acquisition, validated WID 0 SHORT, a byte-aligned delivery through the observed EOM and zero stock recovery calls. Scan **all** nonweak 40-bit pass disagreements with zero measured delay. Record the alternate minus ordinary last-symbol magnitude. Remove the reference field from the capture by writing a sentinel. The selector sees receiver data, available payload length and the margin. Only the final audit compares outcomes with the supplied payload.

Fit each candidate's complex quadratic gain at center timing. The two unique winners must agree before and after adding the projected list to the first and refined union. A changed winner must occur in the refined and projected lists. Preserve every nonpayload bit in decoder output order. Cross requiring a positive boundary margin with vetoing the entire change if more than one block qualifies. Replay individual changes and each distinct selected combination inside the decoder. Require the matching symbol and original word, identical acquisition, WID check, EOM, position, block count and exact expected bytes including all untouched neighbors. Revert the whole delivery on a mismatch.

| Diagnostic group | Both restrictions | Positive margin only | At most one only | Neither |
|---|---:|---:|---:|---:|
| 5271201, 27 stock errors | 27 | 0 | 27 | 0 |
| 5271202, 19 stock errors | 19 | 19 | 0 | 0 |
| 5270801 and 5270903, 18 and 6 errors | 0 each | 0 each | 0 each | 0 each |
| Five exact controls | 5 exact | 5 exact | 5 exact | 5 exact |

All nine exposed bursts showed disagreements at blocks 7 and 10. On 5271201, margins were +0.33127 and +11.17214. Changing just 7 left three errors, just 10 left 24. Together they preserved the 16-bit EOM prefix in block 10 and the full EOM at 424. On 5271202 the margin was −0.89620 at block 7. The five exact controls were 5270901, 5270902, 5270904, 5271203 and 5271204. No block was chosen on any of them.

[Isolation checks](guard528.py) matched the 14 earlier audio digest prefixes. Every one made a native recovery call, so the new branch never ran. This leaves the [previous research routes](clean526-results.md) for 4806902, three marker controls, five regressions, four 471 repairs and 4710427 untouched. This audit tests routing only. Six simulated faults in acquisition, WID, EOM, position, block count and neighboring bits each returned the original object. A valid synthetic edit passed.

## Validation with no address or reference hints

[fade528.py](fade528.py) froze at 69d9b53ccfb619a07cf12a5c7146a9cdae7214cf before fresh decoding. It screens channel gain alone and chooses four interior fades resembling block 7 on 5270801. Only those four signals are decoded from this screen. This enriches a diagnostic sample and cannot estimate a field rate.

| Fresh comparison | Stock | No margin or count restriction |
|---|---|---|
| 5280101–102, original fade and noise | 1 exact, 1 wrong | 2 exact |
| 5280201–204, original fade and new noise | 3 exact, 1 missing | Unchanged |
| 5280501–506, independent single, dual, null, two each | All missing | Unchanged |
| 5281201–204, independent selected single fades | 3 exact, 1 wrong | Unchanged |

Only 5280102 changed. Its block 7 margin was −1.14763. Both arms without the boundary requirement repaired 22 bits at EOM 424. Across 16 fresh comparisons the unrestricted arm went from 7 exact, 2 wrong and 7 missing including nulls to 8 exact, 1 wrong and 7 missing. Zero exact losses, newly wrong deliveries, worsened blocks or null deliveries. The two target diagnostic repairs and the fresh repair on shared inputs do not establish independent performance. No timing or memory qualification for this multiple-replay method.

## Why the independent 20-bit miss survived

5281203 used fade 5281052, noise 5281303, audio SHA-256 prefix 0c78d47e8080f43b. Block 6 disagreed with positive boundary margin +5.78995. The two winners agreed but the proposed word was absent from the projected list. It would change eight bits yet still leave 20 wrong. EOM remained at 400.

[Exact within-state ranks](rank528.py) of the correct word were 735,917 on first pass, 21,934 on refined and 8,634 on projected, each outside width 24. Inserting truth **only for diagnosis** into the 4,400 distinct candidates put it 80th at center timing and 198th and 77th one sample either side. Constant, linear, quadratic and cubic fits gave ranks 427, 56, 80 and 102. A shared projected gain gave 138. Reject list widening alone and changing polynomial degree alone as explanations for this failure.

[Noise decomposition](split528.py) used identical captured lists and locks. The first instrumentation attempt regenerated audio with the channel seed as noise and failed the hash check. Discarded. Replaying the independently seeded baseline passed both audio and full trace checks. The clean and noise grids summed to the observed samples within 1.13e−14. For each candidate, project onto its three-column complex waveform basis. QR independently checked the explained energies. Subtract the best noisy wrong rival's score from the reference score.

| Payload | Clean | Noise alone | Signal × noise | Observed total | Reference rank on four other noises |
|---|---:|---:|---:|---:|---|
| 5281203 | +86.200 | −5.545 | −98.477 | −17.823 | 1, 1, 1, 1 |
| 5280102 | +95.832 | −20.299 | −70.042 | +5.491 | 1, 1, 1, 1 |

The cross term outweighed the clean advantage only on the miss. Both references ranked first without noise. The four additional draws per case hold timing and the forced list fixed. They are score diagnostics, not deliveries.

## Filter sensitivity

[Counterfactual waveform comparison](oracle528.py) holds amplitude scale, neighbors, simulated channel and timing fixed. Regenerate the competing word with no added noise. Compare its squared residual with the reference residual on the original noisy audio. Normalize by clean squared separation. Positive values favor truth. Independently reconstructed Butterworth outputs agree to 1e−11. This test has exact simulator knowledge.

| Payload vs best wrong rival | Before filter | After filter | Known spectrum | Lead estimate |
|---|---:|---:|---:|---:|
| 5281203 | +0.18183 | −0.15535 | +0.14913 | +0.02951 |
| 5280102 | +0.69677 | +0.63920 | +0.69050 | +0.59433 |

Unweighted audio scoring flipped on 5281203 despite unchanged channel information in the templates. The last two columns use inverse noise power with 0.001 of peak added. The lead estimate uses 256-sample Welch windows with half overlap on samples 256–1535. At load 0.01, the lead margin was still negative (−0.02986). The sign depends on regularization. This isolates a possible cause of misranking for one pair. It cannot establish that filtering alone caused the decoder failure.

## Whole-burst test

[front528.py](front528.py) applies inverse square-root weighting to real audio before decoding. It uses the same 0.001 loading and transforms the entire burst offline. A flat transform reproduced input within 1e−11. Only the lead-based version uses estimated noise. A known filter response supplies a simulator comparator. No stock fallback in this test.

| Payload | Stock errors | Known filter | Lead estimate |
|---|---:|---:|---:|
| 5281203 | 20 | 16 | 15 |
| 5280102 | 22 | 0 | 17 |
| 5281204, 5271204 | 0 each | 0 each | 0 each |
| Fresh 5282201 | 16 | 20 | Missing |
| Fresh 5282202 | 23 | 23 | 22 |
| Fresh 5282203, 5282204 | 0 each | 0 each | 0 each |
| Fresh 5282205, dual | Missing | 0 | 0 |
| Fresh 5282206, null | Missing | Missing | Missing |

Frozen before the six fresh comparisons at 6df936157977a850dad7405139e8ddf0d12c3797. The first two reused fades with new payload and noise, the next two used new gain-selected fades and the last two were independent dual and null controls. The lead estimate lost the wrong delivery on 5282201. The known filter increased its errors. Reject unconditional replacement. **Independent dual 5282205 is a new lead.** Both transforms delivered exactly 360 bits where stock stopped after one block. This is one gain on one fresh dual. Neither estimate corrected the targeted independent single fade completely.

## Can three noise estimates safely restore missing deliveries?

[rescue528.py](rescue528.py) leaves all stock deliveries alone. For validated WID 0 with missing EOM, require the pooled estimate and two disjoint 640-sample halves of the lead to yield identical valid deliveries, including bytes, EOM position and block count. They share the entire payload observation. On 5282205 block 1, stock mean correlation 0.23729 fell below 0.25 with pass disagreement. The pooled estimate raised correlation to 0.29964, enabled the alternate and measured a 10-sample delay. The first half alone gave 0.23753 and failed. The second gave 0.28808 and recovered the payload. Reject the unsmoothed three-way rule as ineffective on this trigger.

[edges528.py](edges528.py) fit two eighth-order Butterworth edges and a scale independently to each log noise spectrum. With the same confirmation rule, all three recovered 5282205 at block 1 correlations 0.30814, 0.30630 and 0.29091. The marker controls 4700083, 4700096, 4701004 and 4710427 stayed missing. On 4710427 the first two restored 288 exact bits, the third remained missing. Frozen at ed359f6fb399d07838c641fdb24e407ca29722f1 before 5282601–606. Both new payloads on the target fade and two independent signals were already exact. One independent dual remained missing under every estimate. The null remained silent. No activated fresh gain.

[Correlated error check](marker528.py) froze at 4805745dcecb10642fcadfb052a7af6bbfa3b665. On 4700096 all three fits restored EOM 224 with 12, 18 and 12 errors in block 2. The pooled and second-half outputs were byte-identical. All three shared eight wrong bits. **Reject a two-of-three vote.** On the same fade two new payloads stayed exact in stock. New payload 5282803 with fresh noise 5282903 went from missing to three raw wrong deliveries with 20, 30 and 20 errors in blocks 1–2, sharing seven wrong bits. All differed. The three-way veto kept both dangerous cases missing. This is evidence of correlated mistakes, with no proof that unanimous mistakes are impossible.

## What survived before the missing marker?

[prefix528.py](prefix528.py) compares the incomplete stock bytes with the pooled proposal only up to the proposed EOM. All block numbers start at zero.

| Payload | Compared / proposed bits | Stock errors within overlap | Pooled errors |
|---|---:|---|---|
| 5282205 | 40 / 360 | 0 | 0 |
| 4710427 | 288 / 288 | 3 in partial block 7 | 0 |
| 4700096 | 224 / 224 | 0 | 12 in block 2 |
| 5282803 | 224 / 224 | 18 in block 4 and 16 in block 5 | 5 in block 1 and 15 in block 2 |

On 4700096, stock already had the whole correct payload and lost the marker. Restoring the marker with the pooled filter actively corrupted an earlier correct block. On 5282803 the errors moved between disjoint sets of blocks. Neither complete output was correct. Agreement across the entire overlap would discard the 4710427 repair. Agreement through the last complete payload block would preserve it on these exposed cases. For 5282205, 320 bits have no stock comparison. No prefix policy was promoted.

## Reproduction and scope

Start from [ac32664](https://github.com/Alex-Pennington/mARScom-modem/commit/ac326643afb52faff70692f90b6725eecea87e21) with this directory's new scripts. Prepare the private scratch builds from [527](fold527-results.md) through joint527, including agree526. When the prerequisite builds already exist, skip their completed build steps. Keep private outputs outside Git. Synthetic WID 0 SHORT, simulator source cfe6fb9130ac96556e3358390fef26f396f9be6f, Linux x86_64 AMD EPYC, GCC 14.2.0, static C++17 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. New independent channels are real-first, 9,600 samples/s, −3 dB referenced to 3 kHz, 0.5 Hz two-sigma fading, 450–2550 Hz audio, +75 Hz and +20 ppm unless explicitly sign-reversed in the fixture. Dual delay 1 ms with equal powers. Archived controls retain their original parameters. Stream 13 generates payloads, 100 and 101 supply fades, 1 supplies noise. The null replacement uses the channel seed. Scripts specify every seed, including conditional draws. No RF or production changes. Diagnostic execution includes repeated decoding of identical private audio and cannot estimate single-pass cost.

Set PYTHONPATH to tests/wid0_integrity. Use a clean, private working directory with the prerequisite builds. In order, run the following commands. The guard test needs the blind probe. The rank and split audits need captures from the earlier checks.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/blind528.py" check
python3 "$PYTHONPATH/blind528.py" fresh
python3 "$PYTHONPATH/fade528.py" run
python3 "$PYTHONPATH/guard528.py"
python3 "$PYTHONPATH/rank528.py"
python3 "$PYTHONPATH/split528.py"
python3 "$PYTHONPATH/oracle528.py"
python3 "$PYTHONPATH/front528.py" check
python3 "$PYTHONPATH/front528.py" fresh
python3 "$PYTHONPATH/rescue528.py" check
python3 "$PYTHONPATH/edges528.py" check
python3 "$PYTHONPATH/edges528.py" fresh
python3 "$PYTHONPATH/marker528.py"
python3 "$PYTHONPATH/prefix528.py"
```

## Sindri evidence

The [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955), [240 cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and [earlier job](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) have no new evidence. Recounted 20,720 primary pairs with 108 gains and one exact loss to a new wrong payload. No null deliveries in 192 controls. The controller reports both targets at 709/709 and 59/144 shared decode differences. The receipts and private exports are still unavailable here. Keep the [frozen gate](pool_gate.py) pending. No additional submission.

## Handoff

Test whether complete stock payload blocks can guard a restored EOM without losing repairs inside the block containing the marker. Use prefix528.py and edges528.py on 4700096, 5282803, 4710427 and 5282205. Compare the pooled estimate with each half separately. Before reading labels, map every disagreement relative to the proposed EOM, distinguish missing stock coverage from agreement and require separate evidence for uncovered blocks. Cross the complete-block veto with full three-way confirmation. Trace the last partial block and EOM through both pass decisions. On 5282803 determine whether waveform evidence favors stock on blocks 1–2 and the pooled candidate on 4–5. No splicing based on labels. Preserve stock on ambiguity. Freeze any surviving rule before a small disjoint test including a different passband, delay and power, paired single, dual and nulls. Require an activated independent exact gain, no new wrongs, exact losses, worsened blocks or null acceptance. Retain the 4806902, marker, five regression and 471 controls. Reserve large runs for Sindri.
