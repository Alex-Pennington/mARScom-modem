# 604de · Agreement changes nothing on four archived controls

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject advancement.** All four calls were eligible. Neither arm
changes its incumbent. Both exact words survive and neither wrong
word improves. The veto therefore has zero changes to adjudicate.
The correct word is already scored on every call. More proposals
alone cannot beat the existing wrong winner with this score fixed.

[Plan](paired604dd-results.md#next-check-604de) ·
[observer](archive604de.py) · [rank audit](ranks604de.py) ·
[tests](test_archive604de.py). These are the four −3 dB calls
identified by [604ar](repair604ar-results.md), separate from the
604dd signals but already known diagnostically. Use local x86_64
and the original channel settings and draw order from the pinned
public archive. The native record matches the archived stock
payload, acquisition, ID, EOM, position and block count. Every
observer matches the local waveform digest and both local records.
The flat comparison is local. It is distinct from archived prediction.

| Seed / word | Origin | Errors before and after | Unique visits native / flat | Truth rank native / flat | Winner minus truth |
|---|---|---:|---:|---:|---:|
| 4802051 / 1 | ARM64 | 0 | 39,299 / 40,080 | 1 / 1 | 0 |
| 4802654 / 4 | ARM64 | 25 | 39,544 / 39,639 | 1,234 / 1,207 | 0.013495989 |
| 4906577 / 4 | x86 | 0 | 39,293 / 38,786 | 1 / 1 | 0 |
| 4903793 / 1 | x86 | 18 | 39,868 / 39,436 | 17,564 / 17,929 | 0.024437575 |

The last column agrees across arms. Rank counts distinct visited
words ordered by normalized explained energy then packed word.
Only these four full calls were evaluated. No end-to-end estimate,
independent ARM test or edited receiver.

## Reproduce

Follow the [archive verification](lineage603-results.md#reproduction)
through extraction. Set X to the absolute wid0-exports directory.
Use the [604cw environment](regenerate604cw-results.md#reproduce).
The following creates just the needed observers outside Git.

~~~sh
P=tests/wid0_integrity
B=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/kit604ab.py" "$B/baseline"
PYTHONPATH="$P" python3 -B -c 'from bound604cq import build, observer, Path, sys
build(Path(sys.argv[1]), observer)' "$B/score604cz"
python3 -B "$P/archive604de.py" "$X" "$B"
python3 -B "$P/ranks604de.py" "$B"
(cd "$P" && python3 -B -m unittest test_archive604de)
~~~

Require all counts, unchanged winners and margins within 1e−8.

## Next check 604df

Sindri, I01 / R03. Compare the incoming refined word against the
native winner on these four calls before expansion. Reconstruct the
three native per-offset scores, then omit each 20 ms interval in turn,
recomputing both maxima. Test whether strict support for recovery
under all omissions protects both exact repairs while vetoing either
harmful overwrite. Reject this stability test if neither is vetoed
or either repair is lost. No label-based decisions in the receiver.
