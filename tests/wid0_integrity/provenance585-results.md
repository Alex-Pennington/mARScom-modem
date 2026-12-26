# 585 — WID 0 SHORT correct-endpoint payload provenance

**Decision:** I01 remains open. Archived complete EOM deliveries show multiple distinct error pathways, including corrupted preceding words with no trace eligibility for native recovery and corruption introduced by the refined or final pass. Repairing a marker or only widening recovery is not sufficient. Keep existing protections, factor two and nearest baseline. No candidate score, new decoder run, new waveform generation or admission change.

## Scope and verification

Public diagnostic reader `provenance585.py` uses retained authorized trace529-format records from previous native x86 research. This is a retrospective enriched archive, not a new independent trial panel or production incidence estimate. The private archive cannot be published. No trace, payload, reference, audio, case identifier or private digest is included. Starting public branch checkpoint `70f75ba8810690f096c2591fd500f5c12c187c2c`. Python 3.12.16 / NumPy 2.3.5 on Linux x86-64.

Require one receiver row, matching full SHA-256 of retained audio, matching ready receipt, acquisition/ID, non-null EOM with exact reference bit length and delivered byte count, every committed block, final pass equals emitted bytes plus the native 32-bit marker. No inference of correctness from EOM alone. Each archived stock trace's header identifies block, measured delay, sampling geometry, block quality and alternate performance bit. Three 40-bit rows precede native commit: initial Viterbi, refined/closed-path pass, final native recovered/retained word, all in payload bit order. Compare only true payload bits incl. partial final word, not the marker or padding. A block is **eligible by trace** if .25 <= quality < .32, alternate wins, and measured delay nonzero; this matches the native branch screen but is not an actual recovery-call counter (cached/measured-delay distinction). Final/refined change is measured directly. No-eligibility is not proof of an alternate recoverable word. Audio digest and ready receipt consistency are checked; original generator/reference identity is inherited from the archived capture and not independently regenerated in this run.

53 retained records, all pass audio/ready digest checks. 24 non-null no-EOM covered separately, six null no-EOM, no null EOM. 23 exact-reference-length EOM rows with valid trace and marker: 16 exact, seven wrong. No invalid/missing receipt/trace or differing-length EOM among these retained records. Archive selected by earlier studies: only two of nine settings strata have both wrong and exact rows (six wrong and six exact in these two strata). Settings match is not waveform pairing, and these are not fresh held-out controls.

## Results

| Metric | Final exact (16) | Final wrong (7) |
|---|---:|---:|
| Payload bits | 4,432 | 2,632 |
| Payload-bearing blocks | 117 | 68 |
| Partial payload-bearing blocks | 12 | 7 |
| Initial / refined / final bit errors | 212 / 17 / 0 | 156 / 137 / 145 |
| Initial / refined / final corrupted payload blocks | 12 / 1 / 0 | 8 / 7 / 8 |
| Trace-eligible payload blocks | 6 | 8 |
| Final changes to refined payload within block | 1 | 4 |

All eight wrong final blocks lie entirely before marker (none is a partial payload block); one wrong case has adjacent corrupted blocks. Six wrong blocks are trace-eligible, two not; two cases have damage outside eligibility, one first damaged block is outside eligibility. Four wrong blocks retain refined payload unchanged, four changed it. No wrong block has identical full/partial payload vectors across all three passes, but five wrong cases contain at least one bit persistently wrong in all three.

Bitwise transition counts, flags in initial/refined/final order (1 = incorrect):

| Error path | Final exact | Final wrong |
|---|---:|---:|
| 000 always correct | 4,211 | 2,393 |
| 001 final introduces | 0 | 27 |
| 010 refined introduces, final repairs | 9 | 19 |
| 011 refined introduces, final retains | 0 | 37 |
| 100 refined repairs, final retains | 204 | 56 |
| 101 refined repairs, final reintroduces | 0 | 19 |
| 110 final repairs | 8 | 19 |
| 111 persistent wrong | 0 | 62 |

In wrong complete rows, 27+19 = 46 final wrong bits introduced/reintroduced by final pass relative to refined, while 19+19 = 38 refined errors repaired by final. There are 37 final wrong bits introduced by refinement and retained by final, and 62 persistently wrong. Thus final-pass net +8 errors in the selected wrong subset hides opposed transitions. Six of seven wrong cases include refinement-introduced retained errors; four include final-introduced/reintroduced errors. One wrong case has an entirely bit-exact initial payload and one an entirely bit-exact refined payload (not necessarily disjoint). The exact-control subset contains 212 initial bit errors repaired by refinement or final recovery, including a single changed payload block with 17 refined errors repaired. A blanket first/refined fallback or bypass cannot be justified; these controls are counterexamples.

**Next W0:** I01/I02/I03 separate refined-introduced retained (37), final-introduced/reintroduced (46) and persistent (62) errors. Start with the newly inventoried no-eligibility first-damage mechanism, inspect archived native quality/alternate/delay, initial/refined evidence and existing cross-case controls; do not rank disputed codewords or use truth to choose a replacement. For I03 qualify an independent earlier-known diagnostic that distinguishes harmful rescoring from the exact controls' beneficial rescoring on disjoint matched evidence; if no eligible intact controls or fails, record blocker and advance. No new delivery/admission until independent calibration and full paired integrity acceptance. C85 follow-up remains higher immediate priority to alternate (584 exact extended replay versus native quality).

## Reproduction and validation

```sh
python3 -B tests/wid0_integrity/provenance585.py --self-test
# Only on an authorized local trace529-format evidence root:
python3 -B tests/wid0_integrity/provenance585.py /path/to/private/archive
```

Format-only self-test generates synthetic bytes in a temporary directory, exercises partial final payload errors, exact result, marker mismatch, digest mismatch, null no-EOM and missing receipt, and passed. Repeating the archive reader after adding the format test and conservation assertions gave byte-identical aggregate JSON. This is independently rechecked retained evidence, not a publicly reproducible DSP gain; an external clean clone cannot recover private inputs. No breakthrough issue, no release claim, no new pool request.
