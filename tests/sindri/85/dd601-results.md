# 601 — DD-only RLS and PLL causal separation, bounded transfer

**Decision (2026-12-26): reject all three global DD-ablation policies.** Withholding DD PLL update alone repairs one enriched true-short first (wrong-mode unclean 8064 → correct clean 1368 bits), and vetoes two existing wrong clean long firsts. The latter are not repairs. No disjoint delivery gains and marked paired hard-bit degradation. RLS withholding loses exact/clean first and following deliveries. No production change, no new wrong clean acceptance, no breakthrough.

## Test and identity

On three known target seed twins (5910301, 5980101, 6000201) and three disjoint seed twins (6010001 36 dB AWGN 3200 successor; 6010101 30 dB Poor 6400 successor; 6010201 36 dB Poor decoy/null successor), compare mask 0 native, mask 1 withhold only DD RLS taps/P, mask 2 withhold only DD PLL phase/frequency update, mask 3 withhold both. Scope ONLY offline actual 6400S data-loop adaptation. All known-probe training, hard-decision history shift, native gate, pass B, raw/soft/independent A/B checks and EOM/search policies unchanged; resync subroutine untouched. Every trace verifies zero forbidden tap/phase changes. Truth used only offline. Reject any paired delivery regression, wrong/extra or shifted identity, or worsened common A hard-code signs before considering general policy. 6/6 target native reports reproduce 600 outside CPU and all 12 waveform/reference fingerprints match across masks. No old large panel.

## Paired delivery

| Group (6 native paired waveforms each) | Mask | Exact first / clean | First clean gains/losses | Exact following / clean | Following clean gains/losses | Wrong clean first (new) |
|---|---:|---:|---:|---:|---:|---:|
| Enriched | 0 | 2 / 1 | — | 1 / 1 | — | 3 |
| Enriched | 1 RLS | 2 / 0 | 0/1 | 0 / 0 | 0/1 | 1 (0) |
| Enriched | 2 PLL | 3 / 2 | 1/0 | 1 / 1 | 0/0 | 1 (0) |
| Enriched | 3 both | 1 / 0 | 0/1 | 0 / 0 | 0/1 | 1 (0) |
| Disjoint | 0 | 5 / 5 | — | 2 / 2 | — | 0 |
| Disjoint | 1 RLS | 4 / 3 | 0/2 | 2 / 2 | 0/0 | 0 (0) |
| Disjoint | 2 PLL | 5 / 5 | 0/0 | 2 / 2 | 0/0 | 0 (0) |
| Disjoint | 3 both | 3 / 2 | 0/3 | 2 / 2 | 0/0 | 0 (0) |

Raw first gains/losses: enriched mask1 1/1, mask2 1/0, mask3 0/1; fresh masks 1/2/3 0/1, 0/0, 0/2. No new wrong clean following, extra clean, exact following shift. Null successor rows did not gain false clean following. Fresh 6010101 long 264/7888 remains unclean and following missing in all arms; ordinary short exact native and mask2, both-off loses it. This is an additional unclean recovery case, not new clean wrong. No added baseline wrong-clean research residuals in 601; 15 tracked (14 wrong and one veto) from 600.

For mask2 only: 6000201 ordinary native final mode 3200VS, unclean 8064-bit first; ablation final mode 6400S, clean exact 1368-bit first, same acquisition sample 2413. Mask1 also selects 6400S and exact but unclean; both-off returns wrong mode. Same target's long first 1368/8176 remains wrong and now unclean (veto only), and 5980101 long 1608/8664 similarly becomes unclean (veto only); neither has extended replay in this arm. 5910301 long 400/8504 remains wrong clean. No proof that the one true-short repair transfers or that it was caused by a particular restart/header path rather than downstream adaptation.

## Actual pre-B A signs and selected block outcome

Native trace coverage (before pair dedup): 198/135/171/117 matched known 6400S frames for masks 0/1/2/3 respectively, each frame's native DD y equals the actual pre-B y, no slipped/mismatched included. Compare common frames by same waveform, case, acquisition start, replay, block/frame, and deduplicate exact identical initial/replay pairs by **both** trace/LLR fingerprints. Candidate-only or missing replays are not treated as zeros. This is a conditional common-frame comparison only, not independent samples or global error rate.

| Group | Mask | Distinct matched frame pairs | Base → arm wrong hard code bits | Frame improvements / degradations | Newly wrong-sign formerly exact frames |
|---|---:|---:|---:|---:|---:|
| Enriched | 1 | 45 | 2890 → 5400 | 11 / 29 | 27 |
| Enriched | 2 | 54 | 1069 → 3045 | 2 / 19 | 11 |
| Enriched | 3 | 45 | 2890 → 6510 | 11 / 32 | 30 |
| Disjoint | 1 | 63 | 1687 → 3607 | 4 / 26 | 21 |
| Disjoint | 2 | 72 | 1687 → 2241 | 8 / 6 | 5 |
| Disjoint | 3 | 54 | 1687 → 2983 | 6 / 19 | 16 |

Reference provenance cross-checks 64 full exact B block observations against native agreement totals (correlated replays/arms, not independent). In 5910301 mask2 replay B0 payload 397→0 wrong bits but B0 soft .00568668 remains above .00015; A1 18→148 payload wrong (hard signs 468→596) and B1 soft rises .00004749→.00028548. No accepted gain or valid pass mixing. On 6000201 long same-start extended replay mask1 reduces A1 611→570 payload errors but damages A0 (0→3235); selected B1 soft .00031306 still above gate. Both-off A0 3423 wrong, A1 622 wrong; B1 soft .00163729. Replays absent for 5980101 under all masks and 6000201 under mask2, not evidence of full recovery. Native A updates are materially necessary on these controls; simple global suppression not justified.

## Next

Highest priority C85 stays open. W0 I02/R04 decision-marginalized timing test next as bounded alternate. Then C85 isolate the one 6000201 ordinary final-mode transition (3200VS→6400S) with actual preamble candidate, mode override/restart reason, probe-sign and phase trajectory trace; compare held wrong-mode and genuine alternative-mode controls from distinct public seeds. Require same-start correct mode independent of payload and existing gate, no wrong/extra/missing following and no weakened mode or quality checks. Do not promote global PLL freeze; retain 5910301/5980101/6000201 long cases and unclean 6000101/6000201/6010101 in confidence/recovery. If mode path cannot be independently isolated, move to I11 controlled variance-accounting fault-path unit test; source-level conditional issue, no observed natural failures. Full frozen 49/25/21 identities, original seven and all tracked research residuals, independent transmitter/architectures, full relevant regressions, interoperability/live and controlled cost remain necessary. No candidate qualifies.

## Reproduction

Linux x86_64 g++ 14.2 C++17 -O3, Python 3.12.16. Public source [600](passA600-results.md), checkpoint 96fb08f9284c1f1493b51f6da5cdfa6099f9d129. From repository root:
```sh
python tests/sindri/85/dd601.py --root . --out /tmp/dd601 --phase run
python tests/sindri/85/dd601.py --root . --out /tmp/dd601 --phase summarize
# optional --old /tmp/passA600 verifies prior target report and hashes
```
Executed freshly compiled using prepared 600 copied source. For common A trace comparison, join frame rows by case/start/replay/block/frame within each mask section; deduplicate pairs within a case by block/frame/start and both fingerprints. No raw trace, waveform, data, binaries or caches in Git. No full independent public-clone or production qualification.
