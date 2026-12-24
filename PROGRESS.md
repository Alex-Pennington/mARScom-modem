# Progress

## 2026-12-24 · tyr-marscom-modem-orchestrator-1224-1706

**Task:** size the two hosts for the on-air two-station tests, and decide whether to buy one.

**Result:** no purchase is needed. Har and Gangleri run the stations. Munin takes overflow and offline decoding. Thridi and Jafnhar are too small for a full station.

**What changed**
- This file. No source file changed.
- mARScom-apps#19 opened: `appliance-core` memory growth.

**Measured load** (Gangleri health samples, 939 link minutes, 12-13 to 12-19, station processes only; read by a subagent)

| Load | Median | 95th percentile | Peak |
|---|---|---|---|
| Scanning and a live link, cores | 2.25 | 3.50 | 4.12 |
| Fixed channel, no scanning, cores (derived, not run) | 0.72 | 1.12 | 1.60 |

**Limits of the result**
- The code reading used local checkouts that are behind GitHub `main`: this repo by 176 commits, mARScom-station by 118, mARScom-network by 20, mARScom-apps by 18.
- Har with the scanner and live 110D together is not measured. Thridi and Jafnhar are estimates.
- Radio noise from the hosts near a receiver is not measured.

**Verified**
- `git diff --cached --check`: exit 0. The change is this file only, so no build or test applies.
- `appliance-core` growth: per-day minimum and maximum of `rss_mib`, read from the health samples on Gangleri. The highest is 2,714 MiB on 12-13.

**Next**
- Before a test: stop cluster jobs on Gangleri, install the station on Har, and connect a receiver to each scanning station.
- mARScom-apps#19: find the cause of the memory growth.

**Sessions started:** no background sessions. Four subagents, all finished, nothing to stop.

**Tokens** (`weekly-tokens.py 2026-12-24T17:00:00`, exit 0, read during the wrap)

| Who | Requests | Total tokens | Peak context | Compactions |
|---|---|---|---|---|
| This session | 39 | 7,560,780 | 253,224 | 0 |
| Subagent: station code evaluation | 18 | 2,904,574 | 276,353 | 0 |
| Subagent: check of host sizing | 5 | 378,871 | 107,003 | 0 |
| Subagent: EliteDesk G5 listings | 9 | 538,104 | 89,490 | 0 |
| Subagent: OptiPlex 7010 listing | 7 | 416,977 | 78,322 | 0 |
