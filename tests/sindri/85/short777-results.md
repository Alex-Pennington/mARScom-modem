# 777 · Two different ways to miss a valid following message

December 28 · Sindri · I25 / R18 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/99ea56e849eb06323c66488721fa6ae68e4716ba/SINDRI_BACKLOG.md) · [Receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L1743-L1747)

**Preliminary.** Both missed opportunities occur with ample report
capacity. Stock also misses these inside bursts. No paired stock
losses or wrong clean reports on this diagnostic. Keep these distinct
from [775](trio775-results.md). Do not lower the presence threshold.

| Inside first busy interval | Clean exact third, off | Direct | Probes | Six-probe mean |
|---|---:|---:|---:|---:|
| 80 bytes, strong, clean middle | 0/2 | 0/2 | 0/2 | skipped |
| 80 bytes, strong, muted middle | 0/2 | 2/2 | 2/2 | direct |
| 80 bytes, partial, muted | 0/2 | 0/2 | 0/2 | 0.163 |
| 240 bytes, partial, muted | 0/2 | 0/2 | 0/2 | 0.326 |
| 480 bytes, partial, muted | 0/2 | 0/2 | 2/2 | 0.490 |

Outside controls gave 10/10 thirds per arm. With an intact middle
both opt-ins also delivered the correct 64 bytes in all four inputs.
The first report and bits matched across arms within each input.

At 9600 Hz the truncated 3200S first transmission leaves the receiver
busy until sample 16176 in the strong inside pair. The next two valid
12800US transmissions start at 7024 and 10585. The second ends at
9320. Both opt-ins still see the third sync at 0.999 but skip it
because the last report was clean. Muting only the middle retains
the boundary and restores the third. Outside placement uses 39385.

With the middle silent, blanking 64 sync symbols leaves a 0.806
peak. Only probes can retry it inside. The fixed six positions
include silence after short transmissions. One and two frames fall
below 0.40. Three pass. The receiver reaches the same sync in all
arms. Placement can also change the first decoder's end, so use
the observed busy boundary per input. These are two disjoint
payload seeds after discovery on 7770101, with correlated conditions
and trailing silence. No frequency estimate or change to the 49.

## Reproduce

Use Linux x86_64, Git, Python 3.12 and GCC 14.2 from this checkout.

```sh
git fetch origin main
python3 -B tests/sindri/85/short777.py .
```

[Driver](short777.py) builds the pinned main archive and a trace-only
copy. Require equal report JSON and decoded bits between builds,
all assertions and 60 arm observations. Columns give seed, bytes,
blank symbols, gap samples, mute, join, metric, probes-arm busy end,
presence if evaluated and clean identities per arm (1 middle, 2 third).
Next measure whether newly reachable short reports can pass wrong
at a real EOM under localized data fading.
