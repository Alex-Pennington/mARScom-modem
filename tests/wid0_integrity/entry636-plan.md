# 636 — W0/R05 actual pre-word gate on 6320101

**Active · Sindri · R05/P1 linked W0/I01–03 P0.** 6320101 acquired but emitted no observed Walsh word in three arms. Earlier lock479 (different cases) found WID checksum and wrong-origin alternatives; do not assume they explain this residual. 635 showed I06 existing framing/API risk but exact no-marker policy/interop unresolved; advance next actionable W0/R05. Freeze exact prior input hashes for four selected retrospective 6320101 waveforms (base, clean, target, off-time) reconstructed using 632 allocation; no repeat of prior full panels. Fresh groups 6360101 (−12 dB, delay 11.25 samples, echo .70), 6360102 (−13 dB, delay 14.75 samples, echo .75), both same wanted, paired direct + fixed echo + shared noise, cleaner reduces identical noise 6 dB, null uses the same draw without wanted. No pulse variation, no new overwrite search. 10 total waveforms, two independent fresh groups. Same synthetic 240-bit reference TX, native WID0 factor2, 9600 Hz.

Pin subtree 6bac8a90f66ceb6035023f95cac16c25505a1010. Trace actual nine/single acquisition metrics and checked preamble returns, moving/joint/restore path, selected WID checksum, parity/counts/mode/interleaver/K, actual entry into Walsh, first q/weak guard, final attempted/block/end/skip reason and data start. For the native file probe, report physical direct data start derived from TX extent separately from final selected preamble/grid; do not infer alignment if no valid header. Exact hash replay on retrospective inputs; compare original with traced native result/stdout and all non-trace stderr. Fresh ordinary weak plus cleaner and noise controls; accept only actual gate observation, not inference from absence of word. No changes to acquisition, guard or payload, no ranking absent genuinely new positive.

Linux x86_64 GCC14.2.0, Python3.12, NumPy2.3.5/SciPy, run from research checkout:
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/wid0_integrity/entry636.py --root "$PWD" --out /tmp/636-run
```
Trace and synthetic raw scratch only. No live claim or pool submission.
