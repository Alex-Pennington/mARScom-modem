# Reproduce the Sindri receiver experiments

This directory contains the implementation patches, generators, reference outcomes and regression checks for [#84](https://github.com/Alex-Pennington/mARScom-modem/issues/84) and [#85](https://github.com/Alex-Pennington/mARScom-modem/issues/85). Both run offline. All waveforms come from public source and deterministic inputs. Production builds ignore these files.

## Start here

Use the research branch. The patches target the public sources at [9eaecb1](https://github.com/Alex-Pennington/mARScom-modem/tree/9eaecb147b1d8d70fa39776322af5e86abe7e351). For a stable replay use the handoff commit linked in each issue, which includes those sources plus this kit.

```bash
git clone --branch sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git
cd mARScom-modem
python3 -B tests/sindri/run.py all --quick
python3 -B tests/sindri/run.py all --jobs 2 --out /tmp/sindri-full
```

Tested on Linux x86-64 with Bash, GNU patch, GNU coreutils, GCC 14.2 (C++17 with pthreads), Python 3.12 and NumPy 2.3.5. NumPy is only needed for the full 110A waveform replay. No GitHub token, recordings, external fixture store or cluster submission is needed. Use a new output directory for each run. Omitting `--out` creates one and prints its path. Allow several minutes for full builds and replay. The runner applies patches to temporary copies and exits nonzero on a build or correctness failure. Inspect failed rows before changing a threshold. Floating-point or library differences between platforms can affect marginal decisions.

| Target | Command from repo root | Full run |
|---|---|---|
| #84 | `python3 -B tests/sindri/run.py 84` | Decision comparison, timing and 30 generated whole/stream pairs |
| #85 historical | `python3 -B tests/sindri/run.py historical` | Reconstruct the original buffered experiment, including its older EOM behavior |
| #85 current | `python3 -B tests/sindri/run.py current` | Test the opt-in port against stock and direct acquisition, plus the public post-EOM and stream regressions |

Quick mode runs two timing repetitions, skips the 30-waveform grid and the two existing Appendix C regression suites, and runs just the first 24 paired fixtures per Appendix C target. Use the full run before drawing conclusions. `--jobs` controls concurrent Appendix C cells. Use one job and an idle host for costs. Do not commit build products or generated recordings.

## #84 · Fixed-lag Viterbi survivor ring

[ring.patch](84/ring.patch) stores the survivor rows in a circular buffer, traces the oldest pending bit without a temporary vector, and flushes the suffix with one reverse walk. Metrics, state tie-breaking and positive traceback depth stay fixed. A copied decoder owns its indices and buffer. Reset and flush clear the pending count. Keep zero-depth behavior separate.

For an implementation branch apply the patch at the repo root and enable the macro consistently in **every** translation unit using the decoder. A clean rebuild is required because the layout changes. The runner always compares the untouched public header against a patched build.

```bash
git apply --check tests/sindri/84/ring.patch
git apply tests/sindri/84/ring.patch
# Example for a standalone target
g++ -O2 -std=c++17 -DM110A_RESEARCH_SURVIVOR_RING -Ithird_party/m110-modem/src tests/sindri/84/property.cpp -o /tmp/ring-check
/tmp/ring-check | sha256sum
```

Run the reproduction commands in an unmodified checkout. The runner will refuse a second application of the patch.

- [property.cpp](84/property.cpp) compares 24,000 soft pairs at each depth 1, 2, 7, 35 and 128 with erasures, wraparound, copying, restart, resets and repeated flush. Expect 257,285 identical bytes and SHA-256 `c2ee3054a22e7eed5981faa0bd71d8907e9830784e4f12d60b97af503c4921ce`.
- [bench.cpp](84/bench.cpp) measures elapsed milliseconds per decode, seed 600, 720 and 32,768 steps, depths 35 and 128. The full runner uses 40 decodes per invocation in base/ring/ring/base order and checks the checksum. Inspect `84/timings.json`. The original 30–44% reduction was host-specific. Timing has no fixed pass threshold. Report whole-receiver latency separately.
- [replay.py](84/replay.py) generates 13 modes in clean and AWGN conditions plus four Poor cases, seed 173. Each build sees the same WAV. Compare whole output to whole and stream to stream, including binary payloads, status, block reports and all non-timing fields. Inspect `84/replay.jsonl` for hashes and per-mode verdicts. Equivalence permits shared baseline failures. The original 17 field recordings are private and excluded. Their historical equality cannot be independently rerun from this synthetic suite.

## #85 · Probe-assisted following-burst acquisition

Use [current.patch](85/current.patch) for implementation. It adds an opt-in policy to the buffered receiver. The default remains off. The 48 kHz stream path continues to skip the busy interval because prior samples may have been discarded. Do not enable recovery on a partial buffer.

```bash
git apply --check tests/sindri/85/current.patch
git apply tests/sindri/85/current.patch
```

After applying, rebuild all users of RxConfig. Select the experimental arm before calling the normal buffered decoder.

```cpp
appc::RxConfig cfg;
cfg.busy_recovery = appc::RxConfig::BusyRecovery::probes;
// Use BusyRecovery::direct for the 0.82 control, or BusyRecovery::off for stock.
```

Use [historical.patch](85/historical.patch) **only** through the historical runner. It reconstructs the earlier offline receiver, including its marker handling and experimental switches. It removes newer streaming code in that temporary copy. Never merge this patch into the product or stack it with the current port. The current port preserves the newer post-EOM verification.

The probe arm retries an in-busy peak only after an unclean burst. At default thresholds a peak of at least 0.82 uses the direct path. From 0.45 up to 0.82 require the first six mini-probes to average at least 0.40. Preserve header and clean checks. A failed probe-assisted decode must leave the previous busy extent and EOM state intact. The first port emitted 13 extra unclean reports on truncated decoys. The included guard discards these before emission. Successful retries cannot shorten the busy interval.

### Paired tests and reference counts

[paired.cpp](85/paired.cpp) generates and decodes the same samples for each arm. The first burst is 6400S. Two payloads share each channel seed, ordinary and an earlier embedded marker. The continuous cases append a 64-byte second payload without an inserted gap, then apply a single Poor fading channel, noise and 300–2700 Hz filtering. Each cell uses 12 consecutive seeds, two variants per seed. Exact requires EOM, matching bit length and equal bytes. A recovery also needs a clean verdict. The following report starts at or after join minus 480 samples, as in the original study.

| Following burst | SNR in dB | Starting seeds | Historical direct → probes | Current off → direct → probes |
|---|---|---|---|---|
| 3200S | 24, 27, 30 | 3400001, 3401001, 3402001 | 32 → 56 of 72 | 21 → 25 → 49 of 72 |
| 6400S | 27, 30, 33 | 3600001, 3601001, 3602001 | 8 → 14 of 72 | 8 → 8 → 14 of 72 |
| Truncated 3200S decoy | 24 first, 6 second | 3500001 | 0 → 0 of 24 | 0 → 0 → 0 of 24 |

The direct-to-probe comparison isolates the additional six-probe rule. Both versions gain 24 primary recoveries without paired losses. The paired bootstrap draws 20,000 samples with seed 82045, resampling whole seed pairs within SNR. The primary 95% interval is +19.4 to +47.2 percentage points. The second panel has only five improving seed groups. Its two-sided sign test gives p = 0.0625. These panels use local transmitters and cannot establish independent interoperability or a field false-accept rate.

[expected.json](85/expected.json) freezes counts by starting seed. Arm order is direct, probes for historical and off, direct, probes for current. In the JSONL files those arms are 0, 1 and −1, 0, 1 respectively. Gain index 2i is the ordinary fixture at seed start+i and 2i+1 the embedded marker fixture. Existing wrong first accepts are deliberately counted, including two historical and seven current in the primary panel. Any change to first-burst diagnostics, new wrong following accept, extra clean report, paired loss, unaccounted extra report or changed gain set fails the replay. Inspect per-seed JSONL and process CPU before considering promotion. False accepts, external waveforms, unseen channels and end-to-end cost need separate validation.
