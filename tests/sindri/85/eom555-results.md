# Appendix C first-burst integrity: EOM attribution and transactional replay (555–556)

December 26, 2026. **Preliminary offline research; neither candidate passes the broader integrity gate.** No production change, no new pool job, no breakthrough issue. The baseline is the public [#85 kit](https://github.com/Alex-Pennington/mARScom-modem/issues/85) at b27729a2a157c06c3eaf627c3638b86887f6d7db (current.patch, paired.cpp). The later research HEAD 8e43645130dec5c5adcbb5a9694b3643dc8fae3c adds only WID 0 work and status, not different Appendix C source. All tests here use locally generated public deterministic payloads, no private evidence. Linux x86_64, Intel Xeon Platinum 8573C, GCC 14.2, Python 3.12.16. The instrumented unmodified-policy baseline matched every non-timing output field of the prior fresh public-clone replay across all 504 policy/case observations (168 distinct waveforms x three acquisition policies). This is local paired validation, not independent-transmitter or native ARM64 verification.

## Diagnosis: the seven incorrect first-burst accepts

All seven false accepts on the 72-case 6400S first-burst / 3200S following-burst Poor-channel panel are exact bit prefixes ending at the deliberately embedded EOM. There are zero differing bits in every reported prefix. The selected pass already decodes a nonzero suffix after the embedded marker; counting ones in the next 64 decoded bits gives 23–40. Truth is used only in the scorer. The candidate receiver has no truth payload, true length or join location.

| Seed | True first bits | Selected embedded marker bit | Ones in next 64 | 555 strict result | 555 transaction |
|---|---:|---:|---:|---|---|
| 3400001 | 7760 | 624 | 23 | clean exact | clean exact |
| 3401012 | 8792 | 64 | 40 | rejected exact | veto |
| 3402004 | 7696 | 872 | 35 | rejected exact | veto |
| 3402005 | 7112 | 192 | 35 | rejected exact | veto |
| 3402006 | 7568 | 1496 | 33 | clean exact | clean exact |
| 3402009 | 8248 | 1312 | 33 | rejected exact | veto |
| 3402011 | 8432 | 600 | 30 | clean exact | veto |

The historical 16-of-64 dense suffix screen, applied to both passes without restoring a contradicted marker, resolves all seven raw first payloads, but only three become clean. More importantly, it changes burst extent and the busy recovery decision. Probe following clean exact total 49→49 hides loss of 3400007 and gain of 3402005; a raw exact rejected following 3402009 is lost too. At 3400007 it extends a formerly 248-bit partial first report to 20,736 bits, ending at 3.95958 s instead of 1.44833 s and swallowing the following exact burst. Stock 21→12 (9 losses), direct recovery 25→17 (9 losses and 1 gain). Reject global strict scanning alone. No significance claim follows from a matched aggregate that hides losses.

## 555 transactional repair/veto

Preserve the complete original acquisition/report list and original busy decisions. Only consider baseline clean reports whose selected marker has at least 16 ones in the next 64 decoded bits. Replay with dense-marker rejection. Veto the old clean claim unless a unique candidate shares sample start, mode and variant, decoded prefix including old marker and agreed full A/B payload with the same later EOM and all-zero post-marker fill. Cap accepted extent to at most one additional block, without overlap of any next baseline report. This does not change production, stream, or acquisition logic. The additional replay is full-buffer, not a deployable latency claim.

| Paired waveform panel | Distinct cases | First clean exact | First wrong clean | Probe following clean exact |
|---|---:|---:|---:|---:|
| Frozen primary | 72 | 2→4 | 7→0 | 49→49 |
| Frozen 6400S following controls | 72 | 5→7 | 11→0 | 14→14 |
| Frozen decoys | 24 | 1→2 | 3→0 | 0→0 |
| Disjoint fresh 3200 following | 24 | 0→0 | 5→0 | 16→16 |
| Disjoint fresh 6400 following | 8 | 0→0 | 0→0 | 0→0 |
| Disjoint fresh decoys | 8 | 0→0 | 0→0 | 0→0 |

In the frozen primary, first rejected exact stays 19; rejected nonexact 44→49. Two false accepts are clean exact repairs, five are vetoes, not recoveries. All 49 probe-assisted exact clean following identities survive (24 over direct); 52 raw exact following results including three rejected exact and 20 missing remain unchanged. Stock 21/72 and direct 25/72 following clean exact identities survive. For each of the three policies across all 208 cases, no clean or raw exact delivery lost, no newly wrong clean or extra clean, report counts unchanged. The 26 originally wrong first verdicts here represent distinct waveforms, not 78 independent cases across policies. Five are repaired and 21 vetoed; the scope is the tested panels, not a population bound. The 40 disjoint fresh cases use base seeds 5550001/5550101/5550201/5550301/5550401, four ordinary/embedded pairs per cell. First-burst improvements are shared by the three policies, so pooling their observations as independent is invalid.

Probe-policy measured primary selected-case added CPU is approximately 92–259 ms; fresh maximum observed +366 ms. Primary median -2.2 ms and fresh-primary median +2.0 ms are fixed-order run differences, not a speed gain or controlled cost estimate. RSS not measured.

## Counterexample: zero-rich suffix and block boundary

Using separate 36 dB local Poor and AWGN cases (16 each, two seeds per shape and ordinary/earlier-marker pair), test 64 zero bits after a marker, zero fill to block end, marker six bytes before block end, and appended true EOM exactly ending a block. 555 fails: in AWGN, two wrong clean first each remain in quiet64, quietblock and boundary. Shortfill embedded two are repaired; ordinary two remain exact. One boundary wrong remains in Poor. No lost following exact or new wrong is observed. **Seven residual false accepts across these 32 edge waveforms invalidate 555 as a general integrity fix.**

The component test constructs terminal and longer payloads in 6400S (864-byte information block) with marker offsets 8, 128, 858 and 860 bytes. The shorter waveform's 2,870 symbols are exactly the prefix of the longer waveform's 5,453 symbols, with zero mismatches each. A true EOM plus fill and an embedded EOM plus equally valued payload bits can be symbol-identical through the block boundary. In-block checks alone cannot distinguish these cases. This is an exact property of the local public generator; not an independent on-air/transmitter interoperability result.

## 556 exploratory one-block continuation

Run a separate disjoint 32 edge cases, AWGN seeds 5560001/5560101/5560201/5560301, Poor 5561001/5561101/5561201/5561301 (two ordinary/embedded pairs per cell). At most one replay per clean standard 6400S report, only skip its marker at its original start, cap replay at one additional block and require the same transaction checks. Skip unnecessary replay when a detected next start is within half a block of the chosen endpoint unless the dense test contradicts it. Do not veto a zero-rich marker on the absence of an agreed continuation alone. No acquisition list replacement.

| Panel | First clean exact | First wrong clean | Probe following clean exact |
|---|---:|---:|---:|
| AWGN, 16 waveforms | 8→16 | 8→0 | 16→16 |
| Poor, 16 waveforms | 2→4 | 5→3 | 12→12 |

All three policies share these first-burst results. No new wrong, lost raw exact or lost clean exact, extra clean or report count change in this small panel. AWGN per-shape probe-policy median CPU delta +36.8 to +84.5 ms; Poor -7.6 to +59.2 ms; fixed-order measurements, not streaming cost. No RSS. Three Poor residual false accepts identify two observable mechanisms:

- 5561001 and 5561102: baseline B alone finds exact early marker; after skipping it B finds true later EOM at 8816 and 7416 bits respectively. A does not find the same marker. No admissible A/B consensus, so the original quiet-prefix clean wrong survives. A marker on B alone is not sufficient evidence for a safe repair.
- 5561202: both baseline passes select at bit 6864, leaving only 16 decoded suffix bits, 11 ones. This is a contradiction missed by the fixed 64-bit requirement. Skipping the old marker did not yield a later EOM in either pass in the trace. Baseline following clean exact survives. Need test whether partial suffix and boundary continuation can safely veto the false report, without relaxing acceptance.

556 has not been tested against the frozen 49 primary identities; do not promote or claim it supersedes the narrower 555 primary result.

## Reproduction

Use a clean public checkout of the research branch containing these files; verify Appendix C source and #85 kit remain identical to b27729a2a157c06c3eaf627c3638b86887f6d7db. Requires git, GNU patch, g++ supporting C++17, Python 3.12, standard library, no credentials/private inputs. The scripts build copied source and write generated trace/payload metadata only under the chosen output directory. Start with nonexistent output directories. Reproduce from the repo root:

```sh
git clone --branch sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git
cd mARScom-modem
git diff --exit-code b27729a2a157c06c3eaf627c3638b86887f6d7db -- third_party/m110b-appc/src tests/sindri/85/current.patch tests/sindri/85/paired.cpp tests/sindri/85/appc_research.h
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase primary
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase repair
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase controls
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase fresh
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase edges
python tests/sindri/85/eom555.py --root . --out /tmp/eom555-demo --phase awgn
python tests/sindri/85/audit555.py /tmp/eom555-demo --edges /tmp/eom555-demo --awgn /tmp/eom555-demo
g++ -std=c++17 -O2 -Ithird_party/m110b-appc/src tests/sindri/85/ambiguity555.cpp third_party/m110b-appc/src/{appc_tx,dsp,fec,tables}.cpp -o /tmp/ambiguity555
/tmp/ambiguity555
python tests/sindri/85/lookahead556.py --root . --out /tmp/lookahead556-demo
```

Expected exact categorical results above are paired by label, seed and policy; no numeric tolerance on identities or wrong/loss counts. CPU timing is descriptive, not a pass criterion. Native float/compiler differences require separate checking, not relaxed integrity criteria. The instrumented baseline and experiments ran on the above public clone, but this report is not a verified fresh clone of the newly published kit; whole receiver, ARM64, independent waveform, live and full relevant test suite for a candidate remain outstanding. This is deliberately not a breakthrough publication.

## Next actionable test and acceptance

Start with the three 556 residuals and paired ordinary controls. Log A/B available-bit lengths, post-marker runs and per-block evidence; distinguish an A-pass missing/incorrect marker from an actual disagreement in payload, and a valid continuation from a separately acquired new burst. Test a conservative boundary-aware veto for short nonzero suffix and a corroborated B-only later endpoint using independent block/timing/equalizer evidence; keep B-only disagreement from being accepted simply by weakening A/B. Freeze the original report list and following identities. Reject any new wrong, extra clean, lost clean/raw exact or missed report; a veto is not a repair. Gate on matched frozen primary 49/49 identities (also stock/direct 21/25), zero seven wrong primary, old/fresh controls, and disjoint quiet64/quietblock/boundary/shortfill true-EOM cases. If a candidate survives, check physical termination/next-burst overlaps on independent transmitter waveforms, full relevant regressions, stream latency and CPU/RSS on authorized resources; no production change or pool submission. Otherwise keep underlying wrong endpoint mechanism open and investigate the next priority without rerunning already exhausted candidates.
