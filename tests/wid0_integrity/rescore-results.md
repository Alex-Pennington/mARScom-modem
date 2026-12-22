# Second-pass WID 0 isolation • December 22, 2026

Offline x86_64, maintained factor 2. From the existing generation directory run python3 rescore.py, rescore_holdout.py, rescore_summary.py and boundary.py in that order, each via Python 3. Use fresh output paths. Source fixture and headers from dca8e9586885960c457e2ebf9ec98e56e0521f5b. Scratch instrumentation only. No changes to the QTH bundle.

## Development

Shared acquisition, identical first-pass power threshold and tracking. Only the second-pass metric changes. Compare triangular leave-one-out gain averaging over ±8 versus ±3 neighbours and auxiliary finger selection before versus after that symbol’s smoothed power update. The post-update mask includes current-symbol evidence. It is not an independent estimate. Tracked-only removes auxiliary fingers during rescoring. The mixed score adds half the squared magnitude of each selected correlation to the coherent score.

An early build resolved the original header, so its missing traces were excluded. The corrected harness matched standalone stock delivery class and compared-bit errors on all 14 known cases and four initial fresh controls. At +8 dB, shortening the window fixed both failures (4550021, 4550023). Mask timing alone fixed only 4550023. Tracked-only fixed neither. With the original mask, shortening worsened the two LONG error counts from 13/15 to 32/23. These are selected cases, not rates.

## First held-out panel

24 fresh seeds 4560001–4560024, SHORT, filtered Moderate, 96 pairs. At −3 dB zero offset and ±75 Hz with matching ±20 ppm, plus +8 dB zero offset. All changes in delivery class occurred in the negative-offset cell. All +8 dB controls exact.

| Arm | Exact | Wrong | Missing | New wrong vs stock |
|---|---:|---:|---:|---:|
| Stock | 65 | 4 | 27 | 0 |
| Shorter gain | 65 | 6 | 25 | 2 |
| Post-update mask | 65 | 4 | 27 | 0 |
| Shorter and post | 66 | 5 | 25 | 2 |
| Mixed score | 66 | 5 | 25 | 2 |
| Mixed and post | 67 | 4 | 25 | 1 |

Reject all five under the frozen criteria. The primary shorter-window arm gained and lost one exact delivery. The mixed post-update arm gained two without exact loss (exploratory 95% seed bootstrap interval 0 to 5.21 percentage points), but traded one wrong for another. Seed 4560008 changed from missing to 11 corrupt payload bits despite correct EOM at bit 312. This motivated a separate test.

## Independent boundary-preserving test

Fresh SHORT seeds 4570001–4570024 under the same four conditions. Select the mixed post-update output only if both arms report the same EOM position. In boundary.jsonl the three letters are stock, mixed post-update, selected. Stock delivered 72 exact, one wrong and 23 missing. Selected delivered 71 exact, two wrong and 23 missing. All 24 +8 dB controls exact. Reject.

At negative offsets, seed 4570019 stayed missing instead of accepting 15 bad bits. At positive offsets, seed 4570002 lost an exact message. Both reported bit 176 as EOM but the replacement contained 26 wrong bits. Agreement on the endpoint cannot validate preceding blocks. Next isolate per-block path consistency and training contamination on these development examples before a new disjoint test. No new pool submission or production change.