# WID 0 SHORT · preventing exposure after EOM restoration

**Retain stock factor 2.** The predictive check P can repair payload blocks even without changing the end marker. The receiver cannot infer that all earlier payload blocks are clean from a correct EOM. A conservative option for further study is to keep stock as the endpoint authority and permit P to replace payload only at the same confirmed bit. This prevents newly delivering previously missing messages by construction. It does not prove same-endpoint payload integrity and forfeits genuine marker recoveries.

## Attribution and candidates

On 4700083 the first pass, refinement and recovery made 12, 18 and 22 errors in block 4. Quality 0.287819, re-encoding agreement 0.750, delay +21 samples against five injected. The winning override barely improved held-out prediction (+0.00222049). In block 8 refinement repaired all 21 first-pass errors. P correctly stopped recovery from introducing 20 errors there (advantage −0.01079495), which exposed the existing errors at the correct endpoint, bit 296. Earlier errors were already present before the override. Rejecting the earlier override alone would still have left 18 errors.

All policies use stock and P decisions only. No transmitted information enters selection. If P loses or moves a stock marker, keep stock. At a common endpoint keep P. For an endpoint found by P alone:

- L keeps stock unconditionally.
- S accepts only if every full payload block before EOM has re-encoding agreement above 0.80. This compares the codeword with coherent evidence. The partial final payload block is outside this test.
- D, frozen after the first panel exposed a false alarm, asks for both agreement at or below 0.80 and a change between first pass, refinement or final selection in that block before withholding. Incomplete block accounting fails closed.

All three withhold 4700083. S and D allow the two clean development restores 4700042 and 4700162. L withholds those. This is missing delivery, not a correction or an explicit veto. These diagnostics do not count as gains.

## First independent panel · 4710001–4711116

On 864 weak two-path cases stock delivered 469 exact, 68 wrong and 327 missing. P returned 474/64/326. Both S and L returned 473/64/327. Both preserved four same-endpoint wrong-to-exact changes (4710175, 4710365, 4710420, 4710436). No lost stock exact or newly wrong deliveries. Two-sided paired exact sign p = 0.125. Neither candidate passed the screen.

The sole P-only restoration, 4710427, was clean at bit 288. Block 4 had 0.50 agreement and quality 0.249187 but zero bit errors at all three stages. S incorrectly withheld a genuine repair. D retained it in development. All arms matched on controls, with 105/1/2 at +8 dB, 33/15/48 on a single fading path and no acceptance in 48 noise cases.

## Second independent panel · 684 separate seeds from the 472 series

D was frozen after diagnosing 4710427. Stock had 231 exact, 33 wrong and 168 missing on 432 weak dual cases. P, S, L and D all had 232/32/168. The only change was wrong to exact at the existing endpoint on 4720648. Sign p = 1. All arms matched on controls (106/0/2 at +8 dB, 47/9/40 single path and no noise deliveries in 48 cases). There were no restored markers, so these results cannot establish D's effectiveness on new restorations.

As a separate diagnostic, apply the earlier-block flags as if all 405 P deliveries with correct endpoint and a complete earlier block required confirmation. Of 41 with a corrupt complete prefix, S and D each flagged 38. Of 364 with clean complete prefixes, S flagged 45 and D flagged 24. These are hypothetical flags, not withheld deliveries. The three missed corruptions had agreement 0.825, 0.8375 and 0.850 (4720010 block 0, 4720301 block 1, 4720744 block 8). Agreement alone cannot certify safety, and requiring disagreement misses errors shared by all decoders.

**Decision.** No candidate met the evidence gate. Across both panels only one newly restored EOM was observed and it was correct. No fresh unsafe restoration occurred to test prevention. No new wrongs or exact losses against stock. Keep L as a conservative experimental comparator only. Next measure same-endpoint payload substitutions independently of EOM restoration. Use a dedicated challenge set with independent earlier fading and terminal fading, compare against the unselected panel and keep deliberately enriched cases separate. Do not tune on these test seeds or treat prefix diagnostics as field error rates.

## Reproduction

Use scripts through a414ddb89acf22e3f749ee47491b58d86727360a, tests/wid0_integrity, research branch. Source dca8e9586885960c457e2ebf9ec98e56e0521f5b. In a fresh directory set PYTHONPATH to the script directory. Run generate.py with source root, call predictive_panel.build(), then run eom_trace.py, eom_screen.py, eom_report.py, eom_challenge.py and eom_challenge_report.py with Python 3.12.16. Call eom_report.audit() for the first native spot check. Linux x86_64 g++ 14.2.0 C++17 -O2, glibc 2.41. Keep raw data outside Git.

Both use synthetic 9600 Hz SHORT, 0.5 Hz fading, paired receiver comparisons on unique seeds. Factorial grid of delays 0.5/1/2 ms, secondary powers −6/0/+6 dB and filters 300–2700, 450–2550 and 300–2350 Hz. Both signs of 75 Hz with matching ±20 ppm. Primary −3 dB uses 32 per cell in panel 1 and 16 in panel 2. Controls per panel are 108 at +8 dB, 96 single fading path and 48 filtered noise. Stock and P share execution until a predictive rejection. Replay separately on rejection, then jointly verify all endpoint and class changes. All 27 native stock spot checks passed in each panel. The diagnostic dual-decode policy does not establish real-time cost. Ordered status codes are stock, P, S, L and additionally D in panel 2.

- eom471.jsonl SHA256 038655e822ba8000d1b73337a33398240349c8f19291acacc6e63017b6a4ff61
- eom472.jsonl SHA256 10eee22cad964132cc27aab3146488abeebcb9e1f4f1434b632169564955f167
