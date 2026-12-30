# 604ew · First-pass agreement restores one selected end marker

December 30, 2026 · Sindri · P0 I03 / I01 · preliminary ARM64 candidate

[Plan](agree604ev-results.md#next-check-604ew) · [build](kit604ew.py) ·
[paired receiver](paired604ab.cpp) · [screen](guard604ew.py) · [tests](test_guard604ew.py)

**Advance to ARM64 only.** On the nine previously observed signal
inputs, exact delivery rose from 3/9 to 4/9. One missing to exact,
zero losses, four unchanged wrong deliveries, one identical incomplete
fragment. One selected gain cannot establish general benefit. There
was no gain on the four separate −3 dB controls. No production change.

The paired probe builds stock and trial from the same research source
with finger factor 2, explicit random draw order and no noise redraw.
On 40-symbol, 40-input-bit words the trial saves unrotated correlations
alongside stock. It keeps weak blocks and changed recovery decisions
intact. Only if stock refinement differs from the first pass, the flat
score exceeds stock by more than 1e−9 on first-pass labels, and the
flat refinement agrees with all 40 first-pass bits does it restore that
word. Both arms scan for the end marker normally. The earlier
[unconditional flat study](flat604ab-results.md) is distinct.

| Seed | dB | Stock → guarded on identical samples |
|---|---:|---|
| 4802604 | +8 | Missing after 11 blocks → exact at bit 384 |
| 4802604, 4908437 | −5 | Unchanged wrong with 19 and 21 payload bit errors |
| 29126423 | −3, +8 | Preserved exact 40-bit fragment without EOM, then exact at 384 |
| 4809789, 4904431 | −3 | Unchanged wrong with 22 and 19 errors |
| 4808973, 4907361 | −3 | Exact at 344 and 304 on both arms |
| 33126401, 33126402 | −5, −3 | Both noise controls empty without EOM |
| 33126403 | +35 | Clean single path exact at 352 on both |

All nine stock records matched prior normalized observations.
Across 12 pairs stock and trial used 17.53 and 20.56 CPU seconds,
17.57 and 20.66 elapsed seconds. Peak cumulative process RSS was
15,300 KiB. Sequential stock first, single run. The observed 17%
CPU increase needs independent measurement. No interoperability,
long mode or fleet inference.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16, standard library. Run from
the repository root. Require all listed counts exactly. Costs vary.

~~~sh
P=tests/wid0_integrity
B=$(mktemp -d)
python3 -I "$P/kit604ew.py" "$B/paired"
python3 -B "$P/guard604ew.py" "$B/paired"
(cd "$P" && python3 -B -m unittest test_guard604ew)
~~~

## Next check 604ex

Sindri, P0 I03 / I01. One ARM64 primary for guarded phase only.
Reproduce the 12 pairs separately. Freeze seeds 34126401–34126416
for paired −3 and +8 dB dual-path signals and 16 noise controls.
Require all receipts and reproduction, at least one fresh exact gain,
zero exact or delivery losses, no new or changed wrongs, no changed
retained fragments and no noise completions. Check CPU, elapsed time
and RSS. Group levels by seed. Missing evidence is inconclusive.
