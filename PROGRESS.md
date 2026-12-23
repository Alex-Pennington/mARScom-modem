# Progress

## 2026-12-23, modem-62-turbo-llr

**What changed (issue 62)**

- `third_party/m110b-appc/src/turbo.cpp`: the variance reported with each equaliser output includes the
  variance left in the symbols fed back to it. One variance per segment missed error runs, and wrong
  bits reached the decoder at the LLR clip.
- `third_party/m110b-appc/tests/test_appc.cpp`: `test_feedback_error_variance`.
- `third_party/m110b-appc/docs/TURBO.md`: "Feedback errors", with the cause, the measurements and the rule.
- The unfinished rerun of a block at extrinsic scale 0.2 is removed.

**What was verified**

- `build/dsp/appc_test`, and with `--header` and `--stream`: exit 0 each.
- `python3 conformance/run_line.py 110D-C-9600VL-poor --seconds 1200 --data-seed 113 --chan-seed 113 --build build`,
  with `--rx-path file` and `stream`: PASS, 0 errors of 11,520,000 bits each; 115 allowed.
- `python3 conformance/run_line.py 110B-C-9600VL-awgn --seconds 300 --data-seed 102 --chan-seed 102 --build build`:
  PASS, 0 errors, receive time as before.
- Turbo loop replayed on stored states, 9600VL Poor, 3 dB under the row's SNR, seeds 321-340, 680 blocks:
  2 lost before, 0 now.

**What is next**

- The comparison of the full receiver before and after, on the cluster: Poor rows at lowered SNR, and short
  interleavers.
- The remaining Appendix C rows, in the next full pass. They have not been run with this change.
- The first pass still claims too small a variance between about 12 and 22 dB (TURBO.md, "What remains").
  Not filed as an issue: no `gh` on this host.
