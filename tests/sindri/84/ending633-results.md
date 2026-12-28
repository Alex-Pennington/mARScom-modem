# 633 — physical truncation can trigger pre-existing 600S heuristic EOM

Frozen plan/source: [ending633-plan.md](ending633-plan.md), [ending633.py](ending633.py), commit 0c768026542c25aad6cb21658790c99add091f4d. Linux x86_64 GCC 14.2.0, Python 3.12, NumPy 2.3.5; actual native subtree dcce5acb9f4058e875facc245b8282bd4a29d087. Executed the documented command in a fresh scratch output. 16 unique synthetic waveforms, two disjoint payload seeds, both file and unpaced chunk-479 stream. 16/16 complete native/trace non-CPU summaries, block reports, final-byte fingerprints and return-code identities. No alteration of production RX.

Per-path result (identical counts and outcome for file and stream, not independent observations):

| Group | Waves | Success | True EOM | Heuristic-only EOM | Whole exact | Returned bytes |
|---|---:|---:|---:|---:|---:|---|
| zero-run full | 2 | 2 | 2 | 0 | 2 | 180/180 |
| zero-run physical EOF | 2 | 2 | 0 | 2 | 0 | 45/180 |
| zero-run silence remainder | 2 | 2 | 0 | 2 | 0 | 45/180 |
| ordinary full | 2 | 2 | 2 | 0 | 2 | 180/180 |
| ordinary physical EOF | 2 | 2 | 0 | 0 | 0 | 135/180 |
| ordinary silence remainder | 2 | 2 | 0 | 0 | 0 | 135/180 |
| genuine short full | 2 | 2 | 2 | 0 | 2 | 135/135 |
| noise-only null | 2 | 0 | 0 | 0 | n/a | 0 |

For all four zero-run cuts each path sees no marker (-1), exact 135 decoded bytes (90 legitimate trailing zeros, native threshold 40), and strips all 90 zeros; 1,080 original payload bits missing, zero wrong overlap/extra. Ordinary cuts see no marker, zero trailing zeros, keep 135 bytes (360 missing bits), intended prefix success without EOM. All actual markers were exactly at bit 1440 (long) or 1080 (short), and genuine short retained all 90 intentional trailing zero bytes. Same waveform prefix within each physical intervention, not across distinct payloads. Nulls trigger two offline stream fallback attempts, neither succeeds; signal cases zero offline fallback. No live completion/timing assertion.

**Decision:** specific I06 mechanism confirmed on two independently generated synthetic groups. A physically incomplete standardized burst with long legitimate zero run is labeled EOM by unchanged baseline and additionally loses correct zero bytes. This is a prior integrity exposure, not a new candidate regression, field prevalence estimate or evidence that every correct-prefix success is wrong. No changed receiver, candidate, submission, or breakthrough. Native legacy compatibility constrains any fix. Next 634 uses explicit no-EOM native TX at shared symbol boundary and genuine modern marker-bearing controls to test observational ambiguity and legacy payload loss. Distinguish actual TX no-marker intent from merely cutting a standard waveform. Full relevant integrity, interoperability and regression checks still needed before any change.

**Block-record accounting clarification (same recorded rows, no rerun):** 45 bytes is the final DecodeResult on each path, not the total incrementally reported stream bytes. The four zero-run cuts each emitted two passing 45-byte non-last/non-EOM records (90 bytes), then finish() returned 45 bytes and heuristic EOM; 4/4 concatenated-record/final mismatch with no last marker. Ordinary cuts each emit 135 bytes matching final, with a last record but no EOM. All six complete controls have matching record concatenation, last=true, EOM=true. Distinct finalization-contract risk linked to I06; 635 will verify actual already-emitted/terminal-boundary logic with disjoint controls.
