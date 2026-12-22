# WID 0 error localization and fresh SHORT pilot

December 22, 2026 · Local x86_64 only. Keep factor 2 unchanged. No pool evidence yet.

Run audit.py beside the extracted worker and inputs. From the original generation directory run trace.py then agreement.py via Python 3. The trace columns give payload errors in the affected block for initial Viterbi, original closed path (SHORT only, LONG repeats initial), rescored Viterbi, refined before recovery, and final. The twelve original wrong factor 2 deliveries all had the expected EOM position and exactly one corrupted payload block. The veto missed four.

| Trace ID | Block (zero-based) | Initial | Before optional recovery | Final |
|---|---|---|---|---|
| long-0-4540020 | 0 | 187 | 13 | 13 |
| long-3-4540020 | 0 | 158 | 15 | 15 |
| short-1-4540019 | 0 | 0 | 0 | 10 |
| short-5-4540008 | 7 | 26 | 22 | 22 |

The LONG rows share a seed. Refinement helped but did not finish correction. Of 271 exact factor 2 deliveries, 42 had first-pass payload errors. A wholesale rollback risks losing them. Of the four survivors factor 4 delivered three wrong and one missing.

## Disjoint agreement pilot

Bypassing recovery when original and refined decisions agree fixed 4540019. Reject advancement under agreement-plan.md. No status changed across 48 fresh pairs. At −3 dB +75 Hz/0 ppm each arm had 12 exact, three wrong, nine missing. At +8 dB zero offsets each had 22 exact, one wrong, one missing. These fresh controls are separate from the earlier 48/48.

For each seed 4550021 and 4550023 run trace-build/check SEED short 8 0 0. Rotate each V, C, T, R, F decision right by six bits before concatenating per stage and scanning for 0x4B65A5B2. Both original V and C paths have full correct payloads and EOM. In block 2, rescoring introduces errors even with the same Viterbi algorithm. Seed 4550021 ends at bit 448 with 17 wrong payload bits. Seed 4550023 loses its bit-112 EOM and has 21 payload errors. Optional recovery did not change these counts. The earlier bypass cannot address either failure.

Next isolate gain estimation versus selected fingers in the second pass. Use these seeds for diagnosis only, preserve improvements on first-pass failures and freeze disjoint validation before changing any policy. The cause of the rescoring errors remains open.
