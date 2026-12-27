# 627 — native WID0 floor and first/refined disagreement actually terminate selected misses

**Decision: confirmed selected termination mechanism; preserve all guards, no bypass, W0 remains P0.** [Frozen plan](exit627-plan.md), [driver](exit627.py) published before outcomes at `88f097de3d931dc73cbf2427e26b427990d64309`. Exact receiver subtree 6bac8a90f66ceb6035023f95cac16c25505a1010, factor 2, 603/607 trace-only source plus observation-only exit trace. GCC 14.2.0 x86_64/Python3.12, same public synthetic generator as 622 for only three needed old arms, two fresh independent groups. No rerun of whole panel.

Nine distinct waveforms, 9/9 inherited 603 trace identity plus 9/9 new trace on/off exact stdout and inherited stderr. Actual weak, recovery-band and alternate predicates reconstructed for all 39 observed blocks. Both selected miss rows reproduce [622](local622-results.md) exact first/refined/final errors, cleaner exact. Seven signal waveforms: five full exact EOM, two misses, zero wrong complete; two independent noise-only waveforms no EOM/no Walsh block (acquisition flag alone not delivery). Fresh both stable and cleaner exact, no changed-input gains or new wrongs. Nulls have no observed word or exit predicate; do not impute a successful weak-block veto.

| Seed/arm | Target block q | Alt wins | Prior committed blocks / pending | Cached delay | First/refined/final errors | Actual exit |
|---|---:|---:|---:|---:|---|---|
| 6220104 stable | .2154052782 | 1 | 1 / 0 | 10 | 18/19/19 | weak_disagree |
| 6220104 on-time pulse | .2211816814 | 1 | 1 / 0 | 10 | 20/14/14 | weak_disagree |
| 6220104 cleaner | .6008760107 | 1 | 1 / 0 | not measured | 0/0/0 | true EOM after 7 blocks |
| 6270101 stable | .3548706856 | 1 | 1 / 0 | not measured | 0/0/0 | exact EOM |
| 6270102 stable | .3435773511 | 1 | 1 / 0 | not measured | 0/0/0 | exact EOM |

Both selected misses have block0 q .2573183026, first→refined→final 19→0→0, gate opens, measured lag 10, native recovery winner unchanged; same shared prior input so two calls are not independent. Target block1 q below .25, alternate wins, lag already cached, first/refined disagree. Actual branch exits at `if (weak_block && v != refined) break;` after refinement with only block0 committed, no pending or EOM. Recovery gate does not open because weak, not alternate-family failure or a missing lag. Neither selected full word alternative exact, and relaxing presence/weak agreement risks wrong delivery. Cleaner is altered noise, not a decoder gain. Fresh 6270101 block0 22→0→0 through ordinary refinement despite above recovery band and no recovery call; 6270102 all target and first words exact. Four fresh signal EOMs exact. No independent changed-to-exact native overwrite or new selector.

No receiver or delivery change, no ARM candidate or breakthrough, no new pool. W0 next ranking remains deferred pending genuinely beneficial overwrite and independent signal support. For eligibility review, now separate actual weak-word disagreement from prior above-band/alternate-loss bypasses and entry/no-input aborts. Do not repeat 607/612/614/616/622 scans. Next C85/I09 native marker-free near-marker corruption versus valid short and ordinary same-length controls, not intentional exact marker truncation. Preserve factor 2 and all 49/25/21 identities. Reproduce through freeze; scratch only.
