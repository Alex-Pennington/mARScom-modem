# Progress

## 2026-12-29 · tyr-mARScom-modem-land-1228-2215

**Task:** land PR #90 (issue #84) and PR #91 (issue #85), after the full 99-hour P0/P1 test that Alex requires for a change to the modem core.

**Result:** both are on `main`, both off by default. The landed commit is the tested commit. This file stays on its branch so that `main` remains that commit.

**What changed**
- `viterbi.h`: opt-in fixed-lag survivor ring, behind `M110A_RESEARCH_SURVIVOR_RING`.
- `appc_rx.cpp`, `appc_rx.h`: opt-in buffered probe recovery, `RxConfig::busy_recovery`.
- mARScom-harness PR #45: the run's ledger entry, and a P0 that accepts a candidate built as shipped.

**Verified**
- ARM64, 99-hour P0/P1 (greybeard-pi-cluster PR #96): `summarize.py` gives 99 identical, 5,940 of 5,940 segments; `record.py` exits 0.
- ARM64, greybeard-pi-cluster PR #97: 43 of 43 tasks. `test_m75` passes 70 of 70. The 75 bps repair gives 0 excised frames on 17 inputs; the control excises on 7.
- x86-64, macro off and on: `sh build.sh` passes 8 root and 3 waveform tests; `tests/test_m110_modem_{rx,tx,m75,lan}.py` pass 15, 15, 9 and 6. Macro off only: `appc_test` exits 0.
- Independent source review: no defect with the features off.

**Not verified**
- The 99-hour run had both features off. It cannot reach #91's mode, which acts on buffered decoding only.
- The ring together with the 75 bps repair has run on x86-64 only.
- On ARM64: the tests that need NumPy or SciPy, and `server_output_dir`.

**Next**
- Issues #84 and #85 stay open: each lists what to look at before its feature is switched on. Switching either on is Alex's decision.

**Sessions started:** three workers inside this session, all finished: independent review, 99-hour job, smaller ARM64 jobs.

**Tokens** (`weekly-tokens.py`; peak is the largest context)

| Session | Requests | Input + cache write | Cache read | Output | Peak | Compactions |
|---|---:|---:|---:|---:|---:|---:|
| Coordinator | 63 | 1,096,002 | 12,344,637 | 65,799 | 319,941 | 0 |
| Review | 6 | 123,828 | 358,950 | 9,221 | 123,818 | 0 |
| 99-hour job | 29 | 177,498 | 3,914,045 | 36,989 | 185,885 | 0 |
| Smaller ARM64 jobs | 44 | 257,065 | 8,021,632 | 69,294 | 256,975 | 0 |

## 2026-12-31 · tyr-mARScom-modem-94-1230-2302

**Task:** correct issue #94: the 110A content check can count a wrong byte as verified.

**Result:** corrected, reviewed and on `main` through PR #95. This file stays on its branch.

**What changed**
- `tools/content_check.py`: `verified_bytes` leaves out a byte when part of its coded bits lies in a block that was not judged. Verdict words, `checked_bytes` and `is_real` stay as they are.
- `tests/test_archive_check.py`: tests for that rule.

**Verified, on Munin, x86-64**
- `python3 -IB tests/test_archive_check.py -v`: the new tests give 10 failures on the base code; 6 of 6 pass with the correction.
- The issue's case: 360 before, 359 after. The input hashes match the issue.
- 1,096 correct synthetic messages: the count is 1 byte smaller in 157, and no verdict changes.
- Independent review: approved. 40,000 old-against-new comparisons show only the intended difference.
- `test_m110a_check` (8 pass, 3 skipped) and `test_reencode_serial` (12 pass): the same on base and correction.

**Not verified**
- The 99-hour test is not run. Alex ruled that this change may land without it, because it stays in the check script and its tests.
- `test_live_110a` does not import in this repo alone (`m4_measure` is missing). With that file borrowed from Station, the same 5 tests fail on base and correction for missing tools.
- Fading channels and the live path.

**Next**
- #96: block lines drift on long 150S and 300S messages, and a wrong payload can read real.
- #97: exactly whole blocks without EOM: a wrong last bit can read real at 600L.
- Station's tests and `docs/rx-scheduler.md` hold the old count. The mARScom lead is told; it matters when the suite moves its modem pin.

**Evidence:** scripts and logs are on Munin in `~/work/modem-94/` and `~/work/modem-94-review/`.

**Sessions started:** two workers inside this session, both finished: the correction, the independent review.

A new coordinator, `tyr-mARScom-modem-96-1231-0434` (job 03feb03d, running), takes #96 and #97 on Alex's word of 2026-12-31. Stop it with `claude stop 03feb03d`.

**Tokens** (`weekly-tokens.py`; peak is the largest context)

| Session | Requests | Input + cache write | Cache read | Output | Peak | Compactions |
|---|---:|---:|---:|---:|---:|---:|
| Coordinator | 28 | 396,271 | 4,639,261 | 23,731 | 227,354 | 0 |
| Correction | 23 | 305,750 | 2,602,629 | 37,470 | 165,502 | 0 |
| Review | 16 | 176,065 | 1,844,308 | 34,517 | 176,033 | 0 |
