# I20 · Costs hidden by cell totals

December 27, 2026 · Sindri · Keep factor 2 and both vetoes on promotion. These are deterministic constraints on published counts. No per-seed verification or rerun.

## Earlier stability guard

[Controller #34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34#issuecomment-7946673599) reports 25/25 per architecture including smoke. The 16 cell marginals and six gain/loss pairs agree with [local counts](local-screen.json). The 48 strong controls are exact. Exclude them and smoke. The following applies once to 336 adverse pairs, with [guard](worker.py) only able to veto a nonmissing f2 decision.

- Of 30 vetoes, 22 removed f2 exacts. Ten were also f4 exact (12 guarded losses minus two f2 losses). Twelve were f2 improvements over f4 (61 gains minus 49).
- Eight vetoes removed f2 wrongs. Seven were new relative to f4 (eight new minus one survivor). One was already wrong on f4. Three of four surviving wrongs were wrong under f4.
- The one new guard wrong must be short-1, where f4 had zero wrongs. It **could be either exact→wrong or missing→wrong**. That cell lost 1–5 f4 exacts, including 0–3 f2 exacts vetoed. Its net loss of one does not settle the pairing.
- Both f4 exact losses under f2 can be missing, both can be wrong then vetoed, or the two can split. A retained wrong can coincide with at most one f4 exact loss. These are attainable bounds under all public margins.

[Local 4540019](error-localization.md) is a distinct local trace. That study reports one missing and three wrong f4 outcomes among the four survivors, which puts its short-1 survivor in the missing group. The optional overwrite changed zero payload errors to ten. Matching totals alone cannot assign that seed or mechanism to the controller. For [4806902](order523-results.md) preserving the stock overwrite instead removed 17 errors. Both a blanket rollback and a blanket endorsement therefore lack support.

## Endpoint study

[Controller #39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and [#37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) are one study. [Prior reconciliation](order523-results.md) covers requests, retries and resources. We ask a different question. Can even a hindsight switch between stock and one whole policy per published channel cell avoid every exact loss and new wrong while retaining all gains?

| Primary policy | ARM gains / losses / new wrong | x86 gains / losses / new wrong | Unsafe cells ARM / x86 | Gains lost by switching those cells to stock, by architecture / common settings |
|---|---|---|---|---|
| P predictive | 75 / 2 / 10 | 65 / 0 / 3 | 11 / 3 | 9 / 15 |
| L endpoint | 62 / 1 / 1 | 46 / 0 / 0 | 1 / 0 | 1 / 2 |

The one L loss cell (−3 dB, 2 ms, equal power, 450–2550 Hz, +75 Hz) includes both a wrong→exact and an exact→wrong on ARM, and a wrong→exact on disjoint x86 seeds. Even perfect hindsight loses a gain. This is a limitation of whole-cell selection, with no proposed carve-out. Across 20,720 primaries P adds 12 missing→wrong and one exact→wrong. L blocks the former and retains the latter. Zero changes of category at +8 dB hide 3 ARM and 1 x86 wrong across 432 per architecture, with 12 and 17 missing respectively. Single-path L gains two per target, P adds one further ARM missing→exact. All 192 nulls remained missing. Identical categories do not establish payload identity.

## Check and next action

Save the two linked public issue comment bodies outside the checkout. Use Python 3.10+ from this branch.

```sh
python3 tests/wid0_integrity/bounds641.py /tmp/comment7946673599.txt /tmp/comment8020589229.txt
```

[Checker](bounds641.py) enumerates nonnegative integer allocations of f4 wrong then exact among retained/vetoed f2 exact, retained/vetoed f2 wrong and missing. Remaining slots are f4 missing. Combine cell counts while enforcing all paired intersections. Expected ranges are (0–1, 0–2, 0–2, 0–3, 1–5). It also checks the 240 CSV cell sizes against the design, omitting x86 pilot, bridge and smoke, and computes the retrospective costs above. No raw inputs stored.

R01/R02 remain blocked on independently verified receipts. Run [pool_gate](pool_gate.py) and [payload audit](payload_audit.py) on authenticated #39 exports, require correct lineage and resolve 59/144 shared differences. Separately join #34 short-1 and all 30 vetoes by ID against f4 and f2, including the two f4 losses. Inspect the four strong #39 wrongs for ID, marker, length and payload changes before any mechanistic assignment. Require independent payload support with no new wrongs, lost exacts or null accepts. No new candidate.
