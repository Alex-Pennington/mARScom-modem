# I16 — Actual station false-complete provenance (637)

Owner: Sindri. P0, first historical cluster assignment at the next integrity slot.
Frozen before observing outcomes. No modification to receiver policy or production,
no cluster job. Preserve I06 (633–635 heuristic/legacy-terminal defect) as a
separate mechanism and do not rerun those selected waveforms.

## Evidence and hypothesis

The original [ARM public report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8026147889)
reports 140/240 truncated ML inputs falsely complete; MF zero.
The [reference x86 report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8045635851)
reports 70/120, both variants unchanged. These are controller totals, not
independently verified case receipts. No extrapolation to all modes/field.
See [protocol and pins](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/main/workloads/mars-suite/m110a-study).
Stock source 5c4f4722a19e0683be2f62ba05fc14476335211d;
actual ML observed source cd6a88d9beb198eaedd1e46adff424537677ac2b
(native modem tree 546521d63b6aa87cedd1cd9b8549c4a12d15df13).
Observer differs only in read-only instrumentation of the two receiving files.
Study's MF uses recording IQ adapter (96 kHz, +10 kHz). ML uses Appendix A
DTE, paced 480-sample chunks, 2 s quiet tail, matched private verdict by
final packet ID. Study render truncates at nominal half-data frame, zeros
remainder, not a marked short transmission. The native API may report
success for a good complete-block prefix without an EOM; host LAST means
delivery ended, not true EOM. Hypothesis: both facts can combine to create
an actual **accepted** LAST without marker, distinguished from rejected
advisory LAST, heuristic EOM, and fallback. Trace native end, received
blocks, host rx_end, private verdict, wire LAST separately.

## Frozen small experiment

Two new independent seed groups 6370101 and 6370102; per group and mode
(600S, 1200S, 2400S, 1200L), fresh SHAKE256 512 bytes from ASCII
`sindri-637/<seed>/<mode>`. Check payload contains no bit-aligned or
unaligned accidental standard marker (native or shifted). Full and
nominal half-data zero-suffix share exact PCM prefix and length. True-short
control transmits the first 256 bytes with actual native EOM, not a cut.
One silence and one fresh Gaussian null, one per group. 26 unique WAVs,
no historical panel replication. Pinned public TX generates clean
48 kHz PCM (0.5 s lead, 1 s tail); these are disjoint synthetic controls,
not original archive or Brain waveforms, nor a full protocol replay.
Same cut formula as study render.py: 48000 Hz, 9600*3 or *24 preamble,
frame=960 at 2400, else 800; floor half to frame. Record exact prefix/hash.
MF native recording adapter from observer pin; ML native observer host
and same-source trace-only copy. No strict-quality or gate switch.

Verify each against truth only after capture: exact bytes, overlap/missing
and extra bits, acquired, native EOM sequence, heuristic EOM, success,
block and final packet orders, private acceptance, forced/whole fallback,
clock read count, gaps/drops/late delivery. Require native/trace non-timing
identity for all ML cases, intact/true-short exact accepted+true EOM,
nulls no delivery, paired common PCM prefix. Falsify hypothesis if no
accepted LAST with no marker among cuts; if LAST only rejected, distinguish
framing from acceptance. If trace identity or controls fail, do not
attribute. No candidate, no changed defaults, no live throughput claim.
Future fix must distinguish completion from terminal framing and preserve
valid explicit EOM and deliberate legacy no-EOM prefix deliveries, protect
independent #85 and W0 gains; frozen candidate with zero new wrong/loss/
extra/false complete before consideration for ARM.

Reproduce (Linux x86-64, GCC 14.2, Python 3 / NumPy; no CMake required):
```sh
git fetch origin cd6a88d9beb198eaedd1e46adff424537677ac2b
git worktree add --detach /path/outside/repo/637-src cd6a88d9beb198eaedd1e46adff424537677ac2b
python3 tests/sindri/84/cut637.py --source /path/outside/repo/637-src --out /path/outside/repo/637-run
```
Only loopback sockets and synthesized offline audio; outputs/logs private
outside Git; no RF or cluster commands. Baseline stock/short study
acceptance remains blocked pending full and verified original lanes.
