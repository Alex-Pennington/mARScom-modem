# 678 · Carrier-derived content checks still verify a truncated prefix

December 28 · Sindri · Preliminary I16 · [Loopback](window678.py) · [Checks](check678.py)

**Reject changing the check window as a solution for these two cuts.**
The local modem accepted both truncated messages and sent LAST with
90 bytes. The carrier window and full recording each yielded “content
ok” for the supplied 180 bytes, exactly half the intended 360. Compared
with their intact twins, two exacts lost, two incomplete successes, no
gains or wrong overlapping bits. All six valid controls were exact.
The checker ran after delivery. It verified content without proving extent.

| Arm | Accepted with LAST | Explicit sequence | LAST bytes | Verified bytes in both windows | Checked tail |
|---|---:|---:|---:|---:|---:|
| Cut long | 2/2 | 0/2 | 90 | 180 | 0/2 |
| Genuine short | 2/2 | 2/2 | 90 | 180 | 2/2 |
| Legal unmarked | 2/2 | 0/2 | 0 | 180 | 0/2 |
| Intact long | 2/2 | 2/2 | 90 | 360 | 2/2 |

Both cut windows were [50880,332640) samples out of 533040. The two
legal unmarked controls also had no checked tail. Requiring tail evidence
would lose both. Empty LAST separated them here, but [662](prefix662-results.md)
already demonstrates identical audio with different intended lengths.
Packetization cannot solve that ambiguity. Preserve the delivered prefix
and uncertainty. Independent framing or a known length remains necessary
for the ambiguous cases. Keep I15 explicit false EOM separate.

No packet parser drops or child queue drops were reported. Maximum feed
lateness was 88.73 ms at a nominal 10 ms cadence. These are paced local
station observations, without RTP transport, real-time qualification,
downstream application verdicts or inference about cluster incidence.
Two seeds, related controls, no receiver change.

## Method

Use fresh 1200S seeds 6780101 and 6780102. The 180-byte messages are
prefixes of the 360-byte messages. Leave the long waveform intact or set
everything from sample 110400 to zero, before adding three seconds of
silence on each side. Compare genuine short with explicit marker and
legal unmarked short. Use separate pinned m110_lan processes on loopback,
with no external feed or RF. Supply 480 samples at nominal 10 ms intervals
except the final partial chunk, maintaining the newest sample index.

At carrier and no carrier record the submitted sample count as in
[live_110a](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L1056-L1086).
Compute the [start](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L1141-L1152)
2.6 s before carrier. Use the pinned [Checker](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L763-L789)
with its 1 s tail and again over the entire ring. Run synchronously after
collection to isolate window selection from scheduling. Bind [sequence
logs](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L2059-L2066)
by seed and process order. Verify returned bytes against regenerated
truth, packet order, LAST, local verdict, content coverage and tail.

## Reproduce

Linux x86_64, Bash, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
GCC 14.2 and available loopback sockets. Use a fresh scratch directory.
The unmarked fixture changes only a temporary TX tool. This run copied
the station logs separately during collection. The driver below saves
the same files directly after each trial.

```bash
set -eu
pin=8441166b4dd64f29d19ceba52734959649945981
git fetch origin "$pin"
d=$(mktemp -d)
c="$d/check678"
mkdir "$c"
git archive "$pin" tools/live_110a.py tools/content_check.py third_party/m110-modem | tar -C "$c" -x
(
  cd "$c/third_party/m110-modem"
  cp test/rx/reencode_check.py "$c/"
  flags=(-std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -D_USE_MATH_DEFINES)
  g++ "${flags[@]}" -c api/modem_rx.cpp api/modem_tx.cpp
  for cmd in m110_lan m110a_rx; do
    g++ "${flags[@]}" "$cmd/main.cpp" modem_rx.o modem_tx.o -o "$c/$cmd"
  done
  g++ "${flags[@]}" test/tx/modem_tx_wav.cpp modem_tx.o -o "$c/modem_tx_wav"
  sed 's/cfg.mode = m->second;/cfg.mode = m->second; cfg.include_eom = false;/' test/tx/modem_tx_wav.cpp >test/tx/noend.cpp
  g++ "${flags[@]}" test/tx/noend.cpp modem_tx.o -o "$c/noend"
)
p=tests/sindri/90
OPENBLAS_NUM_THREADS=1 python3 -B "$p/window678.py" "$c" "$d/logs" > "$d/678"
python3 -B "$p/check678.py" "$d/678" "$d/logs"
```

Require exact counts and outcomes. Carrier timestamps and wake delays
vary. Keep logs, generated audio and per-trial data outside Git.
