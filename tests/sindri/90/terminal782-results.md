# 782 · The last 300S block can break native coverage

December 29 · Sindri · P0 I22 and I16 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/45beaab2adf892830335fe18d9044a344c1239b9/SINDRI_BACKLOG.md)

**Do not generalize #95 to late turns.** The proposed marker-first
failure was not established. The later seed lost the native streaming
marker itself. Keep this entire seed out of the paired replay score.

At +3600 ms on 7820101 all four native streams accepted at bit 1920.
Stock step and ramp passed with 47 and 23 wrong bits. Frozen replay
cleared both in window 8, with no prior changes, losses, introduced
errors or wrong passing blocks. File accepted both wrong. Full and
dip passed exactly. Both unedited controls had empty final optima.

At +3900 ms on 7820102 the strict 695 verifier failed its native
shape check. A diagnostic read of the excluded outputs showed:

| Signal | Stream bytes / sequence EOM / accepted | Stream wrong bits in 240 bytes | File bytes / sequence EOM / accepted | File wrong bits |
|---|---|---:|---|---:|
| Full and dip, each | 240 / yes / yes | 0 | 240 / yes / yes | 0 |
| Step | 270 / no / yes | 56 | 240 / yes / yes | 28 |
| Ramp | 270 / no / no | 44 | 240 / yes / no | 34 |

On the step, block 10 passed at 0.760 dB, bytes [225,247).
Block 11 passed at EOF, bytes [247,270). The final 30 bytes exceed
the payload. The ramp failed block 10 at 0.339 dB. Both disturbed
arms had a window 9 shadow correction with apparent marker 1920 and
zero errors on 240 bytes. **No gain credit.** A 12-record native stream
cannot be scored as 11 records under the frozen design. These are
full-length inputs with localized onset of sustained polarity reversal,
separate from cut captures. This diagnostic measures modem outputs,
without evidence of application delivery.

## Reproduction

Use [781 setup](position781-results.md#reproduction), then run

```sh
python3 -B tests/sindri/90/terminal782.py . ../cluster781
```

[Driver](terminal782.py) uses sigma 900. Expect a verifier traceback
with ValueError native on terminal, followed by the excluded rows.
Require all four excluded labels and the table above. Excluded fields
give block count, total bytes, concatenation equality, stream then
file length, acceptance and sequence flags, prefix error counts
(file, stream), stock and shadow end positions, shadow errors and
actions. Tail rows give index, byte bounds, EOF, MMSE, scored, pass
and quality. Never treat a missing observation as a pass.
Next check stock 7277795 from a clean build against these cases and
two fresh seeds using unmodified file and streaming APIs.
