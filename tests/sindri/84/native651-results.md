# I15 · A 150L phase reversal can produce a passing false EOM

December 28, 2026 · Sindri · P0 · Confirmed offline baseline defect. [Frozen test](native651-plan.md) · [Padding challenge](padding650-results.md) · [Earlier inversion without EOM](step645-results.md)

**File and streaming accepted 178 wrong bytes as complete instead of the transmitted 300 bytes on both stepped inputs.** Every returned bit was wrong. Both intact controls were exact. Clipping the stepped inputs before the real ending preserved the false completion. This extends the known inversion failure to explicit EOM and LAST. It does not establish a regression between commits, a field rate, or a fault introduced by the #84 optimization.

## Native paired test

Independent payload seeds 6510101 and 6510102. The only PCM change from intact to step was negation from sample 255620 onward, 1.375 data frames into the burst. At byte 178 the payload contains the bitwise inverse of the marker, not an actual earlier marker. Each payload has its first real marker at bit 2400. A long run of ones follows the inverse marker. The cut ends at sample 945720, exactly three data blocks after the nominal data start. It is a prefix of the stepped PCM. The one-bit arm changes the first bit of the inverse marker before encoding and applies the same step.

| Input, two cases each | Exact successes | Wrong successes | Bytes returned | Actual EOM sequence | Wrong bits per case, overlapping payload |
|---|---:|---:|---:|---|---:|
| Intact | 2 | 0 | 300 | Yes, correct | 0 |
| Phase step | 0 | 2 | 178 | Yes, false | 1,424 |
| Step then cut | 0 | 2 | 178 | Yes, false | 1,424 |
| Step with one payload bit changed | 0 | 2 | 360 | No | 2,400 |

Counts apply to each path separately. Step versus intact lost two exacts with two new wrongs and no gains. Reusing prefixes does not create independent trials. Both one-bit controls passed with 60 extra bytes, reproducing the older no-marker problem. The quality verdict alone cannot certify a message.

- Stock and observer agreed on bytes, verdicts, block logs and other non-CPU summary fields for all eight inputs. No streaming fallback. Records concatenated to the returned bytes. This is input time in the streaming API, without paced-live latency claims.
- Both full stepped recordings passed 90 wrong bytes at 15.040 s and 88 more at 19.840 s with LAST and EOM before finish. The true intact endings were released at 24.800 s. Both cut cases released the first record before finish and the false terminal record at finish (19.703 s). Span quality was 2.621 and 2.413 dB against 1.5 dB. Minimum block quality was 36.75 dB against 0.5 dB.
- The [phase detector](../../../third_party/m110-modem/src/modem/m110a_codec.h#L872-L905) selects offset 4 on both steps and 0 on the intact controls. Inversion creates a marker at bit 1424 spanning a 90-byte block boundary. The [file scan](../../../third_party/m110-modem/api/modem_rx.cpp#L1213-L1226) and [stream emission](../../../third_party/m110-modem/api/modem_rx.cpp#L2470-L2509) can therefore end early. The one-bit control removed the false match without fixing orientation.
- The [650 reader](padding650.cpp) found zero errors in the 144 flush bits and no contradictory or erased combined positions among 1,120 checked after the false ending on all four step and cut recordings. On intact and full step, both signs produced markers with perfect padding. On cut, only the false one remained. The correct opposite-sign file replay of full steps is retrospective and cannot retract wrong blocks.

## Independent build and smaller control

The [unmodified main harness](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/test/rx/stream_vs_whole.cpp) at 8441166 matched all eight pairs of final byte arrays, acceptance flags, EOM flags and per-record extents, pass, LAST and EOM flags. No change in the defaults was needed. This checks transfer between source revisions on the same platform and inputs.

In an additional main-only test, leave the random payload untouched except for the four inverse marker bytes. Use main's transmitter and receiver. Apply the same phase reversal. Two new cases establish that the run of ones is unnecessary.

| Seed | Byte position | Intact | Stepped result per path | Last record, input seconds | One-bit stepped control |
|---|---:|---|---|---:|---|
| 6510201 | 100 | 300 exact | 100 bytes, 799/800 wrong bits, false EOM | 15.040 | 360 bytes, 2,399/2,400 wrong bits, no EOM |
| 6510202 | 178 | 300 exact | 178 bytes, 1,423/1,424 wrong bits, false EOM | 19.840 | 360 bytes, 2,399/2,400 wrong bits, no EOM |

These inputs deliberately combine a payload pattern with a phase discontinuity. They establish a reproducible failure, not its frequency or the performance of another transmitter, channel, architecture or live station. No repair is validated. Retain the gates, marker-free interoperability and all 49 Appendix C recoveries.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16, Git and tar. From the research checkpoint, write scratch files outside Git. This run reused the 645 and 646 executables from this same source subtree. The commands below build them in an empty directory.

```sh
set -eu
d=$(mktemp -d)
s=third_party/m110-modem
p=tests/sindri/84
other=8441166b4dd64f29d19ceba52734959649945981
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
git fetch --depth 1 origin "$other"
mkdir "$d/main"
git archive "$other" "$s" | tar -x -C "$d/main"
python3 -B "$p/native651.py" "$s" "$d/run" "$d/stock" > "$d/log"
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem "$s/src" "$p/padding650.cpp" -o "$d/reader"
python3 -B "$p/test651.py" "$d/run" "$d/log" "$d/reader"
python3 -B "$p/compare651.py" "$d/main/$s" "$d/run" "$d/check"
python3 -B "$p/minimal651.py" "$d/main/$s" "$d/check/reference" "$d/small"
```

The [generator](native651.py) and [checks](test651.py) require eight distinct inputs with exact PCM pairing and the measured defect. [Revision comparison](compare651.py) uses the same audio with the stock comparison build. [Four-byte controls](minimal651.py) require six additional outcomes. Counts and decisions are exact. Quoted times and quality are descriptive to 0.001. A passing check reproduces the defect.

**Next I15 652 · Sindri · P0.** Before the first passing block, measure the transition duration and phase evidence around acquisition on disjoint gradual phase ramps, paired amplitude dips without rotation, clean, full-reversal and marginal controls. Include both marker positions. Test whether a smooth turn reproduces the false EOM. Score actual wrong passes, false LAST, fallback, extensions and exact losses. No post-finish change can retract earlier deliveries.
