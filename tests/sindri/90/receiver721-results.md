# 721 · Clean EOM on four newly wrong C12800US deliveries

December 28 · Sindri · Preliminary Linux x86_64 · I23 P0 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/798287b94562fd3a3b8e437394e6a77e93cf3456/SINDRI_BACKLOG.md)

**Reject.** On 7210104 the scratch receiver changed zero-based bit
113 (symbol 18) on full, quarter-level, short and .90 inputs that
stock delivered exactly. Both file and streaming paths returned
clean EOM at the correct length. The same bit was the sole residual
on .80, .65 and .60 and also failed at zero floor. The losses share
one noisy seed. This is a failed research variant. No production edit,
breakthrough or Pi request.

## Paired receiver result

| Group | Exact both | Wrong to exact | Exact to wrong | Wrong both | Stock → trial bit errors | Newly wrong bits |
|---|---:|---:|---:|---:|---:|---:|
|Four prior sentinels|1|3|0|0|63 → 0|0|
|Four fresh seeds × seven inputs|11|10|4|3|430 → 7|7|
|Same seeds, original zero floor|0|0|0|4|560 → 260|23|

File and stream matched for every event and payload per build.
Count each input once. All 36 pairs ended with clean EOM and the
expected 960 or 1920 bits. Fresh exacts rose from 15 to 21 of 28,
but the four losses disqualify this result. These are four independent
fresh seeds with dependent conditions, insufficient for a rate claim.

The [scratch build](receiver721.py) keeps the native equalizer running
and makes a frame-start copy with tap and covariance updates discarded.
Retain phase tracking and feedback decisions. Apply the blind [715
fit](path715-results.md) to the copy. Replace only the first nonslipped,
unerased first-frame observations for R12800 with one frame per block
before native decoding. Assert one activation per path. Verify PCM
identity and compare receiver bytes with transmitter truth. Paired
sentinels reproduced earlier PCM and stock payload digests for
7120104/.90, 7130103/.65, 7150102/.74 and 7190104/full. They all
ended exact in the trial. The [720 screen](hold720-results.md) did
not generalize.

Next isolate phase, gain and tap effects at 113 and compare with
7190104 bit 1183, which native adaptive processing got wrong.
Test blending on observations without privileging either known label.
Keep the four zero-floor failures open.

## Reproduction

Use [712 setup](residual712-results.md#reproduction) with a clean
scratch path. The paired build uses the pinned 8441166 source.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/receiver721.py" . "$job" > "$d/receiver721"
python3 -B "$p/check721.py" "$d/receiver721"
```

Require exact counts. [Checker](check721.py) prints seed, condition,
stock/trial exact (E) or wrong (W), bit errors in each and introduced
bit count. Full, low, short and floors .90/.80/.65/.60 form the seven
fresh conditions. Count floor .00 separately.
