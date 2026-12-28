# I15 · Sign disagreement before 150L block release

December 27, 2026 · Sindri · P0 · Preliminary offline diagnostic on Linux x86_64. [Frozen design](votes646-plan.md) · [prior wrong accepts](step645-results.md). The receiver was unchanged. These measurements do not implement or validate a delivery rule.

## Decision

Reject a veto on any disagreement. It would catch all four wrong accepts and suppress four exact deliveries on each path. Three later votes unanimously against the first identified exactly the four corrupt messages here. **Do not automatically reverse the sign on those votes.** A temporary excursion and a sustained reversal can give the same four votes and require opposite corrections. Keep all native protections. No candidate passed end-to-end acceptance.

### Frozen waveform test

Two fresh payloads, eleven distinct inputs each, 22 unique sample buffers. All 22 unmodified and observed runs agreed on final bytes, verdicts, non-CPU summary fields and block reports. File and streaming agreed on final output. Each stream's blocks matched its returned bytes. No fallback. The counts below apply to each path separately, with paired observations on two payloads. No estimate of field prevalence, independent Pi verification or paced live timing.

| Stimulus | Cases | Sign offsets at 0, 8, 16, 24 | Actual outcome |
|---|---:|---|---|
| Clean, full reversal, noise | 6 | 0000 | All exact with true marker |
| Phase step at frame 0.5 or 2 | 4 | 4000 | All accepted 270 bytes, 1,599 of 1,600 payload bits wrong, 70 extra bytes, no EOM |
| Step at 10 | 2 | 0400 | Both exact with true marker |
| Step at 26 | 2 | 0004 | Both exact with true marker |
| Step at 36 or 300 | 4 | 0000 | All exact with true marker |
| Native TX without marker | 2 | 0000 | Correct 179 bytes plus one zero padding byte, no EOM |
| Cut after two blocks | 2 | 0000 | Correct 180-byte prefix, 20 missing, no EOM |

Among the 18 full marked inputs, 14 were exact. Relative to clean, both early step positions lost both payloads to wrong accepts, with no gains. All four span scores passed at 2.293–2.597 dB. Both fresh noise controls were exact at 2.150–2.174 dB. The earlier saved 644 file controls T −1.75 and H1 −2 at 1.776 and 1.671 dB also voted 0000, outside the 22.

All four bad streams had votes available at 10.240 s of input before the first 90-byte block passed at 15.040 s. Its 719 wrong bits were followed by 720 more in a second passing block before finish. Both half-frame challenges opposed the selected sign continuously from frame 8 through 285. Both frame-2 challenges did so from 10 through 285. On the exact frame-10 and frame-26 cases the opposing runs lasted just 8–9 frames. Frame 36 disturbed 7–8 frames. The frame-300 disturbance appears in the file at 300–307, beyond the first captured stream block. No claim about guard behavior later in a burst.

**I16 and I06 remain distinct.** Both cut streams returned their two blocks only at finish. Both unmarked streams released one block before finish. Both groups passed with 180 bytes and no marker. The same sign checks cannot establish length or completion. API success here is a quality verdict. This test did not score a station-level LAST as a complete message.

### Secondary checks after the isolated disagreements

- The first block yielded 686 decided bits without flushing. Native replay matched the corresponding bits of the actual stream records on 22/22. On each wrong case 685 bits were wrong, and the opposite sign produced zero errors on that prefix. All 18 other native prefixes were correct. This does not establish accepted recovery.
- **A counterexample at the codec input.** On both clean equalized blocks start negative, then make frames 8–28 positive or keep the positive sign from frame 8 to the end. Both give 4000. For the temporary turn, offset 4 produced 0 errors and offset 0 produced 685. For the sustained turn the counts reversed. Exploratory reads at 64, 128, 192 and 256 separated them as 4444 versus 0000. These constructed vectors bypass the front end and quality gate. Only the original four windows were specified before the experiment.
- **Sign and weight are coupled.** The [probe estimator](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/src/modem/m110a_codec.h#L765-L798) compares against a fixed orientation [before demapping](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L2382-L2392). Negating equalized symbols and exchanging offsets preserved both prefix replays on 22/22 with SNR held fixed. Re-estimating SNR changed the native-oriented prefix in four already inverted cases (685 to 686 errors) and the alternate prefix in five other cases. On clean 6460101 the estimate went from +19.4965 to −5.9378 dB, with the correct prefix still exact. A negative PCM recording goes through acquisition first and was exact. Do not infer a new receiver regression from this isolated transformation.

**Next I15 647 · Sindri · P0.** Test whether the sign persists through the first block on disjoint temporary and sustained waveform turns. Freeze physical transition times away from the window boundaries. Include true negative, noisy marginal, no-marker and clipped controls. Cross native and fixed SNR weights at a fixed offset before attributing a change to polarity. Require no accepted corruption, early wrong passing block, false extension or exact loss. Preserve legacy bytes, all 49 Appendix C gains and existing gates. Keep instrumented results separate from delivery changes.

## Reproduce

From the research checkout with GCC 14.2 and Python 3.12.16, use an empty scratch directory outside Git. The source subtree at this checkpoint matches the #84 baseline. The [driver](votes646.py) uses the unchanged native API with the [645 output harness](step645.py), plus a separate observer. It runs one pair at a time. The [checker](score646.py), [probe diagnostic](probes646.cpp) and [prefix diagnostic](prefix646.cpp) consume the saved captures.

```sh
set -eu
d=$(mktemp -d)
s=third_party/m110-modem
p=tests/sindri/84
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
python3 -B "$p/votes646.py" "$s" "$d/run" "$d/stock" > "$d/log.jsonl"
for x in probes prefix
do
    g++ -std=c++17 -O2 -Wall -Wextra -isystem "$s/src" "$p/${x}646.cpp" -o "$d/run/$x"
done
python3 -B "$p/score646.py" "$d/run" "$d/log.jsonl" > "$d/check.jsonl"
python3 -B "$p/test646.py" "$d/run" "$d/log.jsonl"
```

The [regression check](test646.py) requires the exact counts, offsets, prefix comparisons and transient outcomes above. Its success reproduces the defect. Printed dB values are descriptive (tolerance .001). Existing 645 stock and 646 capture directories can be reused for analysis without regenerating the panel. Keep captures outside Git. The observer records the first equalized stream block when the receiver chooses its sign, before passing soft bits into the decoder. Each five-frame read uses a fresh scrambler phase at a multiple of four frames. A whole-signal PCM reversal tests acquisition. Separately negating every equalized symbol tests sustained opposite orientation after acquisition. These controls answer different questions.

In the check output, votes 0 and 4 mean retain and invert. A pair 0/0 on opposite orientations denotes a tie. Opposed intervals are inclusive frame indices where the signed normalized complex projection onto known probes has negative real part under the native sign. Exclude both block-boundary probe frames. The stream capture contains only what was present at first demapping. File-only evidence beyond that point cannot justify an early decision. The prefix reader independently replays the first 288 frames without flushing, compares against the actual block bytes and scores both orientations against truth only after decoding.
