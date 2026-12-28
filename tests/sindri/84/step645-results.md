# I15 · 150L accepts inverted data after a phase step

December 27, 2026 · Sindri · **P0 open. Reproduced baseline integrity failure on Linux x86_64.** [Frozen test](step645-plan.md) · [startup diagnosis](start644-results.md) · [#84](https://github.com/Alex-Pennington/mARScom-modem/issues/84). Keep production unchanged. Treat this case as a required integrity test before promoting any sign change. The observation concerns the existing receiver. It establishes neither a change caused by the ring optimization nor a field failure rate.

## Paired waveform result

One 180° phase step at the start of data caused **4/4 wrong accepts in file mode and 4/4 in the streaming API**. Both accepted 270 bytes for a 200-byte message with no end marker detected. Each path had four exact losses, four new wrongs and zero gains relative to the four clean twins. Whole-signal sign reversal preserved all four exact deliveries per path. The same cases went through both paths, so do not pool them as independent observations.

| Payload seed | Clean / full reversal exact | Step errors in first 1,600 bits | Extra bytes | Span dB | Minimum block dB |
|---|---|---:|---:|---:|---:|
| 6440101 | yes / yes | 1,600 | 70 | 2.530 | 36.75 |
| 6440102 | yes / yes | 1,600 | 70 | 2.343 | 36.75 |
| 6450101 | yes / yes | 1,599 | 70 | 2.540 | 36.75 |
| 6450102 | yes / yes | 1,600 | 70 | 2.450 | 36.75 |

The first two payloads served as clean controls in 644. The final two were disjoint. Both fresh cases retained the wrong bytes at chunks of 480 and 1,919 samples and with the unmodified [main harness at 8441166](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/test/rx/stream_vs_whole.cpp) at 480. Its clean twins were exact. The two builds used identical PCM. Chunk and revision checks add no independent cases.

All four stepped captures passed three 90-byte streaming block checks. At 480 samples per call the first wrong block was available at 15.040 s of input, the second at 20.000 s, and the final block at 20.705 s with last set and EOM clear. At 1,919 the corresponding times were 15.072, 20.030 and 20.705 s. Sync occurred at 1.110 or 1.119 s, blocks concatenated to the final output, and the file decoder debug line did not recur during streaming. No offline fallback credited. Times measure samples fed, not paced wall time.

## Why acceptance survives

- On the two fresh steps, the first five frames voted **0 to 100** for offsets zero and four. Signed probe projections were −.909 and −.906, then +.988 and +.987 over the rest of block one. The [phase reader](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/src/modem/m110a_codec.h#L872-L907) retains the early choice as the equalizer recovers. Both native outputs inverted all 32 marker bits. With offset zero, isolated codec copies found the exact payload and first marker at bit 1,600. No alternate bytes entered either receiver.
- On the inverted branch, the [conditional start metric](sign643.py) tied masks 0 and 4 on both fresh inputs. Seed 6450101 took mask 4 and the other took mask 0. A blanket complement would leave bit 2 wrong on the former. The earlier uniqueness observation was specific to 643.
- Without a marker the [file path](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L429-L453) keeps whole signal blocks. Both span and block scores exceeded 1.5 and 0.5 dB respectively. Acquisition was single-path at frame zero, with unread countdown. The [extra marker requirement](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L1073-L1110) applies to a different acquisition path. The [stream](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L2472-L2527) can pass wrong bytes before final judgment. A check only at finish would be late.
- Exploratory disjoint five-frame votes starting at frames 8, 16 and 24 all chose zero on the two fresh steps and all twelve 644 captures. Negating those equalized vectors reversed every vote. The discrepancy appeared by frame 13, before the first block. This is a retrospective diagnostic. A genuine persistent negative orientation still needs the opposite correction.

## Reproduce

Linux x86_64, GCC 14.2.0, Python 3.12.16, from the research checkout. Use empty scratch paths outside the worktree. [PCM and API driver](step645.py) · [independent revision check](check645.py) · [fresh-case trace](trace645.py) · [window reader](windows645.cpp). The first driver adds reporting to the test harness only. The second builds the other revision without instrumentation.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
base=b27729a2a157c06c3eaf627c3638b86887f6d7db
other=8441166b4dd64f29d19ceba52734959649945981
git fetch --depth 1 origin "$base" "$other"
mkdir "$d/base" "$d/other"
git archive "$base" third_party/m110-modem | tar -x -C "$d/base"
git archive "$other" third_party/m110-modem | tar -x -C "$d/other"
s="$d/base/third_party/m110-modem"
python3 -B "$p/step645.py" "$s" "$d/cases" > "$d/records.jsonl"
python3 -B "$p/check645.py" "$d/cases" "$d/records.jsonl" "$d/other/third_party/m110-modem" "$d/check"
python3 -B "$p/trace645.py" "$s" "$d/cases" "$d/tools" "$d/trace"
g++ -std=c++17 -O2 -isystem "$s/src" "$p/windows645.cpp" -o "$d/windows"
"$d/windows" "$d"/trace/*/v.eq
```

Reuse the instrumented tools directory from 644 as the third trace argument when available. To check earlier windows also pass its existing */v.eq files. Require 14 primary harness rows counting the two chunk checks, matching bytes and verdicts, exact error counts, native quality within .001 dB, and fresh window pairs 4/0 then 0/4 three times. The checker reproduces a defect. Correct receiver behavior would reject or deliver exactly, including before finalization. This deterministic, noiseless, single-transition challenge has no independent transmitter, timing distribution, RF or Pi validation.

**Next · I15 646 · Sindri · P0.** Before the first streamed block, test whether disjoint probe votes separate transient from sustained sign changes with acquisition fixed. Freeze fresh transition positions including within and after the voting windows, exact near-threshold controls, genuine negative controls, valid marker-free block endings and clipped bursts. Require zero new wrong, early bad blocks, false extensions or exact losses. Preserve legacy interoperability, all integrity gates and all 49 Appendix C gains. Any ambiguous conflict keeps the change experimental. No unconditional rotation, complement, threshold change or global marker mandate.
