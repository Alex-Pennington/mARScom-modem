# 719 · Separating equalizer adaptation from gain tracking

December 28 · Sindri · I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/922722a306c37cfd4bee8d3054ec051c8e19d211/SINDRI_BACKLOG.md)

**Advance to independent screening only.** With tap adaptation frozen
and [715 gain tracking](path715-results.md), all 13 damaged inputs
had exact first-block payload bits and all 15 exacts stayed exact.
Freezing phase as well gave the same counts. These are offline
observations on four fresh, internally paired seeds. Neither copy fed
the decoder, so there is no candidate delivery, new EOM or live gain
measurement. Production and the protected probe paths are unchanged.

## Controls matter

The [stock receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp)
skips the second pass for R12800. It reported clean with EOM on all
28 synthetic inputs with matching file and stream results. **Undipped
noise seed 7190104 was already wrong.** At full and quarter level,
bit 1183 (zero-based) was wrong at symbol 197, label 56 instead of
40. Its short control stayed exact. Preserve this pair for I23.
Do not attribute those errors to the dip.

The original exact-control assertion stopped at the fourth seed. Retain
the first 21 observations. Capture only seed four again with transmitter
XOR positions recorded even on damaged controls. For the first three
groups, intact labels reproduce native bad symbol indices and bit
counts. For group four correct the intact reference using the transmitter
XOR mask and check every differing bit on all seven traces. Reproduction
now emits the masks throughout. All errors were inside the first block.

| Seed | Full | Low | Short | .90 | .82 | .74 | .66 |
|---|---:|---:|---:|---:|---:|---:|---:|
|7190101|0|0|0|0|0|18|34|
|7190102|0|0|0|0|4|21|38|
|7190103|0|0|0|0|0|6|31|
|7190104|1|1|0|1|9|23|36|

## Paired first-block errors

[Copy](shadow719.py) the frame-start equalizer four ways in a scratch
build. Require exact parity for every native complex output in copy zero,
and stock stdout and payload parity on both paths. Each copy updates
decision history from its own decisions. Restore weights and covariance
after each step to freeze taps, or restore both phase and frequency
to their starting values to freeze phase. [Score](check719.py) direct
slicing and the same blind 715 fit on each copy.

| Frozen state | Gain fit | Wrong bits | Full corrections / 13 | Lost exacts / 15 | New wrong symbols |
|---|---|---:|---:|---:|---:|
|Neither|Off|223|0|0|0|
|Neither|On|15|7|0|0|
|Taps|Off|306|2|3|89|
|Taps|On|0|13|0|0|
|Phase|Off|225|0|0|2|
|Phase|On|14|7|0|0|
|Both|Off|308|2|3|89|
|Both|On|0|13|0|0|

No short tail label changed. Reject either freeze alone without
gain tracking. Test both tap-frozen combinations on disjoint draws
before receiver integration. Any new error, remaining wrong, changed
ending or exact loss fails. The 49 protected recoveries remain required.

## Reproduction

Use [712 prerequisites](residual712-results.md#reproduction) and an
empty scratch output location. Count each file/stream pair once.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/shadow719.py" . "$job" > "$d/shadow719"
python3 -B "$p/check719.py" . "$d/shadow719"
```

Require exact counts. Each summary row lists both gain settings in
table order with an extra final column for changed short tail symbols.
