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
