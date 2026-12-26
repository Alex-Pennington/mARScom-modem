# mARScom modem

The modem owns signal processing and waveform codecs. The [link layer](https://github.com/Alex-Pennington/mARScom-link) consumes the channelizer, frequency shift and Appendix A headers. Station permissions, tuning, service policy and keying stay with the station. [Release index](https://github.com/Alex-Pennington/mARScom)

## Build and test offline

Use Linux, CMake 3.20+, GCC with C++17 support, Python 3.12, NumPy and SciPy. Run from this checkout.

```sh
JOBS=4 sh build.sh build
```

| Build directory | Contents |
|---|---|
| build/dsp | Channelizer benchmark, channel cutter, Appendix A vectors, 110B Appendix C transmitter, receiver and quick loopbacks |
| build/bM/bin | 110A RX/TX, WAV generator, Appendix D RX/TX and modem LAN service |

The two CMake projects retain their own release flags. The script runs seven root CTests and three selected waveform tests. For all 31 Appendix C profiles run `build/dsp/appc_test`. The air_preflight test compares payloads in each family. Several voice tests skip without the external reference coder. Station integration tests and the live adapters use the [assembled pair](https://github.com/Alex-Pennington/mARScom/blob/main/PHASE3.md). No hardware is needed for the release suite.

## Source and license

Extracted from [greybeard-ale-public at 9e790b61](https://github.com/Alex-Pennington/greybeard-ale-public/tree/9e790b613d5d88330b50681082e6b70f83ca57d8). Paths under src, tests, tools and third_party retain their original layout. The two payload helpers from tools/gale_rx.py now live in tools/modem_payload.py so live_110d can import them independently of the controller. A new test covers binary unescaping and private file replacement. The maintained modem import, its [import record](third_party/m110-modem/IMPORTED.md), [Appendix C integration notes](third_party/m110b-appc/INTEGRATION.md) and license headers are preserved. The ignored historical review folder is omitted.

See [GPLv3](LICENSE), the [waveform license](third_party/m110-modem/LICENSE) and [codec2 LGPL terms](third_party/m110-modem/extern/codec2/COPYING). External reference implementations remain excluded.

## On-air modem-only harness

**Bench entry point** — Use [Station e17](https://github.com/Alex-Pennington/mARScom-station/blob/2d4270a2994c7b423143f10ca87ae6556cbf936a/docs/harness.md#engineering-e17--bidirectional-modem-payloads) from the pinned suite for issue 3. The following file utilities support development and review. Do not use them to replace station takeover, keying or recording. Station uses D1U where these standalone vectors use D1US.

[Bench task](https://github.com/Alex-Pennington/mARScom/issues/3) · [Coordination](https://github.com/Alex-Pennington/mARScom/issues/1)

Build with the command above. Use a fresh run ID and new directories. The sample selects three modes, one in each family. Omit `--modes` to generate 13 standard serial tone, 31 Appendix C and 55 Appendix D profiles at 3 kHz. Each round generates separate 64-byte payloads for A to B and B to A. The seed, run ID and case ID determine the bytes. No higher layer framing, ALE, 5066, queues or messages are involved.

```sh
python3 -IB tools/air.py prepare run01 --run bench01 --seed 39 --modes 1200S,C3200S,D3S --rounds 1 --window 3600
python3 -IB tools/air.py preflight run01 check.json
mkdir captures
```

1. Verify the printed plan SHA-256 at each endpoint. Review plan.json for case order, source WAV digest and duration. Preflight runs decoders on TX files and always marks its report as preflight. Use only cases with verified preflight. The window is elapsed seconds including gaps. A partial run can be reported.
2. The bench agent must use the approved station procedure for authorization, frequency and emission selection, identification, levels, pre-key checks, duty cycle, interlocks, unkey and abort. Stop if the station cannot safely play a raw waveform under those controls. **This tool never authorizes or keys a radio.** No live run is part of CI. Do not use a kiosk message or network transport to carry the test data.
3. For each authorized case, start the far-end capture first. Route the indicated mono 48 kHz PCM16 WAV through the controlled transmit audio path exactly once. AB means station A transmits. BA reverses the roles. Capture the complete received burst with preamble and tail as mono PCM16 at 8, 16 or 48 kHz, up to 180 seconds. Use the same filename under captures. Keep even silent or undecodable recordings. Stop at the window boundary or earlier if the station requires. Never schedule overlapping transmissions.
4. Export the actual start offsets in seconds from the station log into offsets.json, for example `{"001-1200S-AB": 12.5, "001-1200S-BA": 52.0}`. Omit unavailable recordings. Keep original captures and station records private. Run the following only for genuine over-the-air captures using actual station labels, UTC start, observed conditions and log reference.

```sh
python3 -IB tools/air.py log run01 captures --A "$LEFT" --B "$RIGHT" --utc-start "$UTC" --station-log "$LOG_ID" --conditions "$CONDITIONS" --offsets offsets.json
python3 -IB tools/air.py score run01 captures report.json
```

The log binds the plan, source files and recordings by SHA-256. The scorer rejects duplicate or identical TX files, digest changes, overlapping starts and late bursts. This checks consistency. Only independent station records establish RF provenance. The script cannot enforce station policy or stop external playback.

The report groups by mode and direction. Burst errors count absent or extra bytes as eight wrong bits each. Group BER uses only complete synchronized payloads with successful termination. Loss and sync failures remain separate. Exact goodput uses correct payload bits divided by scored waveform seconds. Real-time factor is decoder wall seconds per capture second, excluding input conversion. Peak Linux memory is in KiB for the driver and its largest child. Exit 0 requires all bytes exact, 1 indicates complete evidence with errors, and 2 indicates incomplete evidence. Invalid manifests and tool failures require investigation. Preserve failed runs and report partial coverage explicitly.

These are field observations. Calibrated performance testing needs controlled channel conditions under 110A §5.3.2.5 Table XVI, 110B Appendix C Table 17 and 110D §D.6.1 Table D-LXIV. The latter specifies a long interleaver and 20-superframe preamble. These short field vectors use three superframes for Appendix D. They cannot certify compliance.

For future Raspberry Pi work, distribute identical plan and recording files to workers and run score locally with a native build. Compare per-case outcomes with the same plan and evidence digests. Archive the code revision and host details alongside the report. The [pilot queue](https://github.com/Alex-Pennington/greybeard-pi-cluster) currently accepts its synthetic BPSK workload only. No queue adapter or RF access is assumed.

## Checks on a pull request

Every pull request and push to main starts the `suite` workflow. It assembles the suite from the index pins with your commit in place of this repository's pin, and runs what `tools/harness.py select` picks for the changed paths. Modem changes always run the real decoders, the summary page without the cluster and the path map check. A check that fails runs again on the base commit: only a failure the base does not have turns the run red, and the others are listed by name as KNOWN. A change that needs a second repository names it in the pull request body, for example `Suite-With: mARScom-contracts@pull/12`. To run one part by hand, see [Pull requests in the harness guide](https://github.com/Alex-Pennington/mARScom-station/blob/main/docs/harness.md#pull-requests).
