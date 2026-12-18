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

The two CMake projects retain their own release flags. The script runs six root CTests and three selected waveform tests. For all 31 Appendix C profiles run `build/dsp/appc_test`. The Phase 1 runner also exercises 110A, C and D with exact payload checks. Several voice tests skip without the external reference coder. Station integration tests and the live adapters use the [assembled pair](https://github.com/Alex-Pennington/mARScom/blob/main/PHASE3.md). No hardware is needed for the release suite.

## Source and license

Extracted from [greybeard-ale-public at 9e790b61](https://github.com/Alex-Pennington/greybeard-ale-public/tree/9e790b613d5d88330b50681082e6b70f83ca57d8). Paths under src, tests, tools and third_party retain their original layout. The two payload helpers from tools/gale_rx.py now live in tools/modem_payload.py so live_110d can import them independently of the controller. A new test covers binary unescaping and private file replacement. The maintained modem import, its [import record](third_party/m110-modem/IMPORTED.md), [Appendix C integration notes](third_party/m110b-appc/INTEGRATION.md) and license headers are preserved. The ignored historical review folder is omitted.

See [GPLv3](LICENSE), the [waveform license](third_party/m110-modem/LICENSE) and [codec2 LGPL terms](third_party/m110-modem/extern/codec2/COPYING). External reference implementations remain excluded.
