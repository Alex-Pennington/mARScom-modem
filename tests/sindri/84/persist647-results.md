# I15 · What the first block can establish about 150L polarity

December 28, 2026 · Sindri · Preliminary offline diagnostic, Linux x86_64. [Frozen paired design](persist647-plan.md) · [Earlier four-window test](votes646-results.md)

**Keep the current gates.** The later votes recognized inverted blocks in these waveforms, but a periodic disturbance fooled the same check in both directions in a codec replay. There is no validated correction. Do not promote a sign change or relax quality limits.

## Native file and streaming

Two unseen payload seeds (6470101 and 6470102), twelve inputs each. Count paired paths once. All 24 unmodified and observed runs matched on final verdicts, bytes and block summaries. File and streaming API results agreed on bytes and acceptance. Each stream's concatenated records matched the returned bytes. These are synthetic paired controls, without independent transmitter, Pi or paced live coverage.

| Stimulus | Inputs | Seed 6470101 | Seed 6470102 |
|---|---:|---|---|
| Clean, full reversal, sustained reversal at 6.375 | 6 | All exact | All exact |
| Reversal at 1.375, sustained or restored at 151.375 or 273.375 | 6 | Three wrong accepts | Three wrong accepts |
| Reversal at 1.375, restore at 33.375 | 2 | Rejected inverted | Rejected inverted |
| Reversal at 6.375, restore at 33.375 | 2 | Rejected exact bytes and marker | Rejected exact bytes and marker |
| Noise only / same noise with early reversal | 4 | Exact / rejected inverted | Both exact via fallback |
| Marker-free / cut | 4 | Both pass, no EOM | Both pass, no EOM |

Of 20 marked full-length inputs, nine returned exact success including two fallback cases, six passed corrupt and five were rejected. Within each of the three corrupt arms, comparison with clean gives two paired exact losses, two newly wrong deliveries and zero gains. These are two payloads with repeated challenges. The six corrupt cases all produced 270 bytes for 200 expected without EOM. Both first and second 90-byte records passed before finish. The first had 719–720 wrong bits, the second 720. The first block’s probe evidence appeared at 10.24–10.38 s of input, 4.66–4.80 s before the first passing record. The four later windows all opposed the selected sign on all six.

A return at 33.375 falls inside the [1,440-symbol quality span](../../../third_party/m110-modem/api/modem_rx.cpp#L695) of 36 frames. Both starting times resulted in rejection despite opposite payload outcomes. Later returns fall outside this span. For seed 6470101 the sustained early turn and both late returns all scored 2.53 dB, while restoring at 33.375 scored 0.89 dB. A global relaxation would risk inverted bytes. Keep the gate and track the lost exact cases under I15.

The two 6470102 noisy inputs both finished by replaying the recording without a streaming decision. They have no pre-release votes and do not count as on-time live delivery. The two legal 179-byte marker-free messages retained their padding byte. Both cut messages returned 180 correct bytes of 200. A sign test cannot distinguish these endings.

## Weight isolation

All 22 available first-block replays matched the 686 emitted prefix bits. One stream (6470102, return at 273.375) buffered 295 frames at decision time. Only the first 288 entered the replay, matching [native demapping](../../../third_party/m110-modem/api/modem_rx.cpp#L2382-L2392). The six accepted inversions had 269–277 opposing frames out of 281. The seven exact marked successes with stream evidence had 0–8. The four unmarked or clipped controls had none.

At the native sign, both fixed +2 dB and the estimate from negated symbols changed one bit on the same two already inverted prefixes (6470102 sustained and return at 273.375), from 685 errors to 686. Neither changed any other selected prefix. At the alternate sign those weights changed one and two prefixes respectively. The alternate sign alone gave zero prefix errors on all six accepted inversions. A correct prefix is insufficient evidence for a complete message or an accepted gain.

## Can a periodic disturbance hide from the four votes?

This exploratory replay tests a sampling limitation. On each seed use the clean and sustained early captures. Negate four five-frame stretches of the first equalized block, including both data and probes. Start every 64 frames at either 32 (between votes) or 64 (on votes). Hold duration at 20 frames. Rerun demapping and traceback. No RF, synchronization, decision feedback or API delivery is simulated by this intervention.

| Starting frame | Clean prefix | Early inversion | Four-window flag on clean / inverted |
|---|---|---|---|
| Unchanged | 0 errors | 686 / 685 errors | no / yes |
| 32 | 0 errors | 686 / 685 errors | no / yes |
| 64 | 0 errors | 685 / 685 errors | yes / no |

Both seeds gave both kinds of error at start 64. Across frames 5–285 the same disturbance produced just 20 opposing frames on clean and 257 on inverted at either start. The 281-frame count excludes the original decision and last two boundary probes. Opposition means a negative real projection on the known probe after applying the native sign. As a separate retrospective check, [646](votes646-results.md) saved scores showed 0–9 opposing frames for 14 exact controls and 276–278 for four wrong accepts. These observations helped select the statistic. They cannot validate a threshold.

**Next I15 648 · Sindri · P0.** Stress the 281-frame majority on unseen first blocks. Vary the duration of a contiguous polarity excursion across half a block and compare probe and data evidence on the same symbols. Measure both orientations before flush and distinguish undecodable mixtures from recoverable inversions. Reject any rule that loses an exact control, allows a passing wrong block or corrupt delivery, or extends a payload. Keep marker-free interoperability, all gates and the 49 Appendix C recoveries. No decoder change in this study.
## Reproduce

Linux x86_64, Python 3.12.16, GCC 14.2. Run from this research checkout. The modem source tree matches [#84](https://github.com/Alex-Pennington/mARScom-modem/tree/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem). Use a new scratch directory. This run reused the unmodified 645 native and 646 observer executables. The commands build both from source when absent.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
s=third_party/m110-modem
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
python3 -B "$p/persist647.py" "$s" "$d/run" "$d/stock" > "$d/log"
g++ -std=c++17 -O2 -Wall -Wextra -isystem "$s/src" "$p/probes646.cpp" -o "$d/run/probes"
g++ -std=c++17 -O2 -Wall -Wextra -isystem "$s/src" "$p/weights647.cpp" -o "$d/run/weights"
python3 -B "$p/check647.py" "$d/run" "$d/log" > "$d/check"
python3 -B "$p/count647.py" "$d/check"
python3 -B "$p/period647.py" "$d/run"
python3 -B "$p/test647.py" "$d/run" "$d/check"
```

The [driver](persist647.py) uses [646](votes646.py) to compare observer and stock verdicts, final bytes and block summaries. The [checker](check647.py) verifies the input inventory, hashes, sign choices and emitted records. For each offset, [weights](weights647.cpp) reports prefix error counts under native, +2 dB and opposite-orientation SNR estimates, then Hamming distances from the native-weight prefix for the other two estimates. All three demap the original equalized symbols at that offset. The opposite-orientation estimate uses negated symbols only for estimating SNR. [Periodic stress](period647.py) prints start, votes, selected and alternate errors, sparse flag and opposing frame count. [Regression assertions](test647.py) reproduce the defect. Keep raw captures outside Git and reuse them for follow-up.

For the separate retrospective comparison, supply the [646 checker](score646.py) output as a second argument to [count647.py](count647.py). No 646 audio rerun is needed.
