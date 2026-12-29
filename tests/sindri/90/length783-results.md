# 783 · Stock 300S reports success with a 30-byte overrun

December 29 · Sindri · P0 I22 and I16 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/85914b89ff944dbb41d06844c0b8e63fffcb8544/SINDRI_BACKLOG.md)

**Reproduced on unmodified [7277795](https://github.com/Alex-Pennington/mARScom-modem/commit/7277795f3b98a300d80f2be224141048cc38aed0).**
On a fresh late step (7830101), stock streaming reported success
with no EOM, 270 bytes for a 240-byte message and 50 wrong bits in
the first 240 bytes. All 12 emitted blocks passed. Whole-file decode
of the identical samples reported success and EOM at 240 bytes but
had 17 wrong bits. The other new step was rejected on both paths.
The discovery case reproduced exactly. This fault is present on
the earlier 8441166 baseline too. No attribution to recent merges.

| Seed | Input | File wrong bits | Stream wrong bits in first 240 bytes | Worst dB | Both report success |
|---|---|---:|---:|---:|---|
| 7820102 replication | step | 28 | 56 | 0.76 | yes |
| 7820102 replication | ramp | 34 | 44 | 0.34 | no |
| 7830101 fresh | step | 17 | 50 | 1.12 | yes |
| 7830101 fresh | ramp | 29 | 46 | 0.39 | no |
| 7830102 fresh | step | 34 | 51 | 0.29 | no |
| 7830102 fresh | ramp | 24 | 48 | 0.35 | no |

All six turn inputs produced 240 bytes with file EOM versus 270
without streaming EOM, including the rejects. All six paired intact
and amplitude-only dip controls were exact, accepted at 240 bytes
with EOM and 11 streaming blocks. Discovery and new seeds are
separate. These are selected synthetic conditions, no field rate,
application delivery or live latency claim.

## Decision

The stream [finish path](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L2908-L2951)
can keep whole interleaver blocks when it finds no sequence.
Twelve times 180 bits gives 270 bytes. The [quality decision](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L1213-L1251)
requires EOM for certain acquisitions only. The two accepted turns
exceeded the 0.50 dB block floor. EOM alone cannot guard the file
path. Why the two native paths diverge before EOM remains open.

Keep [782](terminal782-results.md) exclusions and the original
[ARM64 scope](report780.md). Do not count any gain from the shadow
on these longer outputs. Next compare the last two blocks of
demapped soft values, combined inputs, first differing decided bit
and sequence before and after flush across paths. Require unchanged
outputs under observation and matched controls. Do not require EOM
globally on legitimate unmarked messages.

## Reproduce

Use Linux x86_64, Python 3.12, Git and GCC 14.2 in the research checkout.

```sh
git fetch origin main
git clone https://github.com/Alex-Pennington/greybeard-pi-cluster.git ../cluster783
python3 -B tests/sindri/90/length783.py . ../cluster783
```

[Driver](length783.py) archives the landed source and builds
modem_tx_wav and stream_vs_whole with default features. Only the
hash-checked signal generator from cluster 18d28ef is used. Each
payload uses its own seed and sigma 900 at 48 kHz, a 3900 ms shift
from 36% of active audio, a 50 ms ramp or dip, and 480-sample
stream chunks. It compares actual dumped bytes to the generated
truth and checks concatenated blocks against the final stream.
Expect 12 rows. After seed and treatment, file then stream each
give success, EOM, length, prefix error count and minimum dB.
Last fields are emitted block count and all-pass. Require the table
above within 0.02 dB and all six controls. Extra bytes are counted
by length, excluded from bit errors.
