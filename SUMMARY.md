# MIL-STD-188-110 conformance: simulator records, one per table row

- Modem commit: `0b815b7f7cd5ca82fa38e40ed5570984657f7009`
- Runner commit: `3ca1b7b979a458985d5968662d92d6949d2e74d4`
- Seeds: data 1, channel 1
- Full length: every record is a conformance record

Rows: 116. Runnable 91: pass 22, fail 10, not yet run 59. Gaps (no TX/RX path, not run): 25.

| Row | Table row | Rate | Signal | Result | Errors / allowed | Record |
|---|---|---|---|---|---|---|
| 110A-4800Z-1fixed | Table XX | 4800 | 3600 s | **PASS** | 367 / 17280 | [110A-4800Z-1fixed__conformance__d1c1.json](records/110A-4800Z-1fixed__conformance__d1c1.json) |
| 110A-4800Z-2f-2ms-0p5hz | Table XX | 4800 | 3600 s | **FAIL** | 2445578 / 17280 | [110A-4800Z-2f-2ms-0p5hz__conformance__d1c1.json](records/110A-4800Z-2f-2ms-0p5hz__conformance__d1c1.json) |
| 110A-2400L-1fixed | Table XX | 2400 | 3600 s | **PASS** | 0 / 86 | [110A-2400L-1fixed__conformance__d1c1.json](records/110A-2400L-1fixed__conformance__d1c1.json) |
| 110A-2400L-2f-2ms-1hz | Table XX | 2400 | 3600 s | **PASS** | 3 / 86 | [110A-2400L-2f-2ms-1hz__conformance__d1c1.json](records/110A-2400L-2f-2ms-1hz__conformance__d1c1.json) |
| 110A-2400L-2f-2ms-5hz | Table XX | 2400 | 3600 s | **PASS** | 736 / 8640 | [110A-2400L-2f-2ms-5hz__conformance__d1c1.json](records/110A-2400L-2f-2ms-5hz__conformance__d1c1.json) |
| 110A-2400L-2f-5ms-1hz | Table XX | 2400 | 3600 s | **PASS** | 0 / 86 | [110A-2400L-2f-5ms-1hz__conformance__d1c1.json](records/110A-2400L-2f-5ms-1hz__conformance__d1c1.json) |
| 110A-1200L-2f-2ms-1hz | Table XX | 1200 | 3600 s | **PASS** | 0 / 43 | [110A-1200L-2f-2ms-1hz__conformance__d1c1.json](records/110A-1200L-2f-2ms-1hz__conformance__d1c1.json) |
| 110A-600L-2f-2ms-1hz | Table XX | 600 | 3600 s | **PASS** | 0 / 21 | [110A-600L-2f-2ms-1hz__conformance__d1c1.json](records/110A-600L-2f-2ms-1hz__conformance__d1c1.json) |
| 110A-300L-2f-5ms-5hz | Table XX | 300 | 3600 s | **FAIL** | 676723 / 10 | [110A-300L-2f-5ms-5hz__conformance__d1c1.json](records/110A-300L-2f-5ms-5hz__conformance__d1c1.json) |
| 110A-150L-2f-5ms-5hz | Table XX | 150 | 3600 s | **FAIL** | 17038947 / 5 | [110A-150L-2f-5ms-5hz__conformance__d1c1.json](records/110A-150L-2f-5ms-5hz__conformance__d1c1.json) |
| 110A-75L-2f-5ms-5hz | Table XX | 75 | 3600 s | **PASS** | 0 / 2 | [110A-75L-2f-5ms-5hz__conformance__d1c1.json](records/110A-75L-2f-5ms-5hz__conformance__d1c1.json) |
| 110B-4800Z-1fixed | Table XX | 4800 | 3600 s | **PASS** | 405 / 17280 | [110B-4800Z-1fixed__conformance__d1c1.json](records/110B-4800Z-1fixed__conformance__d1c1.json) |
| 110B-4800Z-2f-2ms-0p5hz | Table XX | 4800 | 3600 s | **FAIL** | 2378033 / 17280 | [110B-4800Z-2f-2ms-0p5hz__conformance__d1c1.json](records/110B-4800Z-2f-2ms-0p5hz__conformance__d1c1.json) |
| 110B-2400L-1fixed | Table XX | 2400 | 3600 s | **PASS** | 0 / 86 | [110B-2400L-1fixed__conformance__d1c1.json](records/110B-2400L-1fixed__conformance__d1c1.json) |
| 110B-2400L-2f-2ms-1hz | Table XX | 2400 | 3600 s | **PASS** | 3 / 86 | [110B-2400L-2f-2ms-1hz__conformance__d1c1.json](records/110B-2400L-2f-2ms-1hz__conformance__d1c1.json) |
| 110B-2400L-2f-2ms-5hz | Table XX | 2400 | 3600 s | **PASS** | 449 / 8640 | [110B-2400L-2f-2ms-5hz__conformance__d1c1.json](records/110B-2400L-2f-2ms-5hz__conformance__d1c1.json) |
| 110B-2400L-2f-5ms-1hz | Table XX | 2400 | 3600 s | **PASS** | 0 / 86 | [110B-2400L-2f-5ms-1hz__conformance__d1c1.json](records/110B-2400L-2f-5ms-1hz__conformance__d1c1.json) |
| 110B-1200L-2f-2ms-1hz | Table XX | 1200 | 3600 s | **PASS** | 0 / 43 | [110B-1200L-2f-2ms-1hz__conformance__d1c1.json](records/110B-1200L-2f-2ms-1hz__conformance__d1c1.json) |
| 110B-600L-2f-2ms-1hz | Table XX | 600 | 3600 s | **PASS** | 0 / 21 | [110B-600L-2f-2ms-1hz__conformance__d1c1.json](records/110B-600L-2f-2ms-1hz__conformance__d1c1.json) |
| 110B-300L-2f-5ms-5hz | Table XX | 300 | 3600 s | **FAIL** | 487000 / 10 | [110B-300L-2f-5ms-5hz__conformance__d1c1.json](records/110B-300L-2f-5ms-5hz__conformance__d1c1.json) |
| 110B-150L-2f-5ms-5hz | Table XX | 150 | 3600 s | **FAIL** | 17038829 / 5 | [110B-150L-2f-5ms-5hz__conformance__d1c1.json](records/110B-150L-2f-5ms-5hz__conformance__d1c1.json) |
| 110B-75L-2f-5ms-5hz | Table XX | 75 | 3600 s | **PASS** | 0 / 2 | [110B-75L-2f-5ms-5hz__conformance__d1c1.json](records/110B-75L-2f-5ms-5hz__conformance__d1c1.json) |
| 110B-C-12800VL-awgn | Table C-XVII | 12800 | | GAP | | not run: Appendix C 12800 bps has only the ultra-short setting in third_party/m110b-appc (src/tables.cpp: 12800 is allowed with US only); the row needs the very-long interleaver |
| 110B-C-9600VL-awgn | Table C-XVII | 9600 | 3600 s | not run yet | | |
| 110B-C-9600VL-poor | Table C-XVII | 9600 | 18000 s | not run yet | | |
| 110B-C-8000VL-awgn | Table C-XVII | 8000 | 3600 s | not run yet | | |
| 110B-C-8000VL-poor | Table C-XVII | 8000 | 18000 s | not run yet | | |
| 110B-C-6400VL-awgn | Table C-XVII | 6400 | 3600 s | not run yet | | |
| 110B-C-6400VL-poor | Table C-XVII | 6400 | 18000 s | not run yet | | |
| 110B-C-4800VL-awgn | Table C-XVII | 4800 | 3600 s | not run yet | | |
| 110B-C-4800VL-poor | Table C-XVII | 4800 | 18000 s | not run yet | | |
| 110B-C-3200VL-awgn | Table C-XVII | 3200 | 3600 s | not run yet | | |
| 110B-C-3200VL-poor | Table C-XVII | 3200 | 18000 s | not run yet | | |
| 110B-C-9600VL-doppler-shift-p75 | C.6.3 (no table) | 9600 | 300 s | **FAIL** | 179923 / None | [110B-C-9600VL-doppler-shift-p75__conformance__d1c1.json](records/110B-C-9600VL-doppler-shift-p75__conformance__d1c1.json) |
| 110B-C-9600VL-doppler-shift-m75 | C.6.3 (no table) | 9600 | 300 s | **FAIL** | 508625 / None | [110B-C-9600VL-doppler-shift-m75__conformance__d1c1.json](records/110B-C-9600VL-doppler-shift-m75__conformance__d1c1.json) |
| 110B-C-9600VL-doppler-sweep | C.6.4 (no table) | 9600 | 3600 s | not run yet | | |
| 110D-4800Z-1fixed | Table XVI | 4800 | 3600 s | not run yet | | |
| 110D-4800Z-2f-2ms-0p5hz | Table XVI | 4800 | 3600 s | not run yet | | |
| 110D-2400L-1fixed | Table XVI | 2400 | 3600 s | **PASS** | 0 / 86 | [110D-2400L-1fixed__conformance__d1c1.json](records/110D-2400L-1fixed__conformance__d1c1.json) |
| 110D-2400L-2f-2ms-1hz | Table XVI | 2400 | 3600 s | **PASS** | 3 / 86 | [110D-2400L-2f-2ms-1hz__conformance__d1c1.json](records/110D-2400L-2f-2ms-1hz__conformance__d1c1.json) |
| 110D-2400L-2f-2ms-5hz | Table XVI | 2400 | 3600 s | not run yet | | |
| 110D-2400L-2f-5ms-1hz | Table XVI | 2400 | 3600 s | not run yet | | |
| 110D-1200L-2f-2ms-1hz | Table XVI | 1200 | 3600 s | **PASS** | 0 / 43 | [110D-1200L-2f-2ms-1hz__conformance__d1c1.json](records/110D-1200L-2f-2ms-1hz__conformance__d1c1.json) |
| 110D-600L-2f-2ms-1hz | Table XVI | 600 | 3600 s | not run yet | | |
| 110D-300L-2f-5ms-5hz | Table XVI | 300 | 3600 s | not run yet | | |
| 110D-150L-2f-5ms-5hz | Table XVI | 150 | 3600 s | **FAIL** | 17038947 / 5 | [110D-150L-2f-5ms-5hz__conformance__d1c1.json](records/110D-150L-2f-5ms-5hz__conformance__d1c1.json) |
| 110D-75L-2f-5ms-5hz | Table XVI | 75 | 3600 s | not run yet | | |
| 110D-C-12800VL-awgn | Table C-XVII | 12800 | | GAP | | not run: Appendix C 12800 bps has only the ultra-short setting in third_party/m110b-appc (src/tables.cpp: 12800 is allowed with US only); the row needs the very-long interleaver |
| 110D-C-9600VL-awgn | Table C-XVII | 9600 | 3600 s | not run yet | | |
| 110D-C-9600VL-poor | Table C-XVII | 9600 | 18000 s | not run yet | | |
| 110D-C-8000VL-awgn | Table C-XVII | 8000 | 3600 s | not run yet | | |
| 110D-C-8000VL-poor | Table C-XVII | 8000 | 18000 s | not run yet | | |
| 110D-C-6400VL-awgn | Table C-XVII | 6400 | 3600 s | not run yet | | |
| 110D-C-6400VL-poor | Table C-XVII | 6400 | 18000 s | not run yet | | |
| 110D-C-4800VL-awgn | Table C-XVII | 4800 | 3600 s | not run yet | | |
| 110D-C-4800VL-poor | Table C-XVII | 4800 | 18000 s | not run yet | | |
| 110D-C-3200VL-awgn | Table C-XVII | 3200 | 3600 s | not run yet | | |
| 110D-C-3200VL-poor | Table C-XVII | 3200 | 18000 s | not run yet | | |
| 110D-C-9600VL-doppler-shift-p75 | C.6.3 (no table) | 9600 | 300 s | **PASS** | 177839 / None | [110D-C-9600VL-doppler-shift-p75__conformance__d1c1.json](records/110D-C-9600VL-doppler-shift-p75__conformance__d1c1.json) |
| 110D-C-9600VL-doppler-shift-m75 | C.6.3 (no table) | 9600 | 300 s | **FAIL** | 448071 / None | [110D-C-9600VL-doppler-shift-m75__conformance__d1c1.json](records/110D-C-9600VL-doppler-shift-m75__conformance__d1c1.json) |
| 110D-C-9600VL-doppler-sweep | C.6.4 (no table) | 9600 | 3600 s | not run yet | | |
| 110D-D-wid0L-awgn | Table D-LXIV | 75 | 3600 s | not run yet | | |
| 110D-D-wid0L-poor | Table D-LXIV | 75 | 18000 s | not run yet | | |
| 110D-D-wid1L-awgn | Table D-LXIV | 150 | 3600 s | not run yet | | |
| 110D-D-wid1L-poor | Table D-LXIV | 150 | 18000 s | not run yet | | |
| 110D-D-wid2L-awgn | Table D-LXIV | 300 | 3600 s | not run yet | | |
| 110D-D-wid2L-poor | Table D-LXIV | 300 | 18000 s | not run yet | | |
| 110D-D-wid3L-awgn | Table D-LXIV | 600 | 3600 s | not run yet | | |
| 110D-D-wid3L-poor | Table D-LXIV | 600 | 18000 s | not run yet | | |
| 110D-D-wid4L-awgn | Table D-LXIV | 1200 | 3600 s | not run yet | | |
| 110D-D-wid4L-poor | Table D-LXIV | 1200 | 18000 s | not run yet | | |
| 110D-D-wid5L-awgn | Table D-LXIV | 1600 | 3600 s | not run yet | | |
| 110D-D-wid5L-poor | Table D-LXIV | 1600 | 18000 s | not run yet | | |
| 110D-D-wid6L-awgn | Table D-LXIV | 3200 | 3600 s | not run yet | | |
| 110D-D-wid6L-poor | Table D-LXIV | 3200 | 18000 s | not run yet | | |
| 110D-D-wid7L-awgn | Table D-LXIV | 4800 | 3600 s | not run yet | | |
| 110D-D-wid7L-poor | Table D-LXIV | 4800 | 18000 s | not run yet | | |
| 110D-D-wid8L-awgn | Table D-LXIV | 6400 | 3600 s | not run yet | | |
| 110D-D-wid8L-poor | Table D-LXIV | 6400 | 18000 s | not run yet | | |
| 110D-D-wid9L-awgn | Table D-LXIV | 8000 | 3600 s | not run yet | | |
| 110D-D-wid9L-poor | Table D-LXIV | 8000 | 18000 s | not run yet | | |
| 110D-D-wid10L-awgn | Table D-LXIV | 9600 | 3600 s | not run yet | | |
| 110D-D-wid10L-poor | Table D-LXIV | 9600 | 18000 s | not run yet | | |
| 110D-D-wid11L-awgn | Table D-LXIV | 12000 | 3600 s | not run yet | | |
| 110D-D-wid12L-awgn | Table D-LXIV | 16000 | 3600 s | not run yet | | |
| 110D-D-wid13L-awgn | Table D-LXIV | 2400 | 3600 s | not run yet | | |
| 110D-D-wid13L-poor | Table D-LXIV | 2400 | 18000 s | not run yet | | |
| 110D-D-static-3k-wid2L | Table D-LXV | 300 | 600 s | not run yet | | |
| 110D-D-static-3k-wid10L | Table D-LXV | 9600 | 600 s | not run yet | | |
| 110D-D-static-3k-wid12L | Table D-LXV | 16000 | 600 s | not run yet | | |
| 110D-D-static-6k-wid2L | Table D-LXV |  | | GAP | | not run: Appendix D 6 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-6k-wid10L | Table D-LXV |  | | GAP | | not run: Appendix D 6 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-6k-wid12L | Table D-LXV |  | | GAP | | not run: Appendix D 6 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-9k-wid3L | Table D-LXV |  | | GAP | | not run: Appendix D 9 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-9k-wid10L | Table D-LXV |  | | GAP | | not run: Appendix D 9 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-9k-wid12L | Table D-LXV |  | | GAP | | not run: Appendix D 9 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-12k-wid2L | Table D-LXV |  | | GAP | | not run: Appendix D 12 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-12k-wid10L | Table D-LXV |  | | GAP | | not run: Appendix D 12 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-12k-wid12L | Table D-LXV |  | | GAP | | not run: Appendix D 12 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-24k-wid5L | Table D-LXV |  | | GAP | | not run: Appendix D 24 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-24k-wid10L | Table D-LXV |  | | GAP | | not run: Appendix D 24 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-24k-wid12L | Table D-LXV |  | | GAP | | not run: Appendix D 24 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-48k-wid5L | Table D-LXV |  | | GAP | | not run: Appendix D 48 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-48k-wid10L | Table D-LXV |  | | GAP | | not run: Appendix D 48 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-static-48k-wid12L | Table D-LXV |  | | GAP | | not run: Appendix D 48 kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h) |
| 110D-D-wid10L-doppler-shift-p75 | D.6.4 (no table) | 9600 | 300 s | **PASS** | 20 / None | [110D-D-wid10L-doppler-shift-p75__conformance__d1c1.json](records/110D-D-wid10L-doppler-shift-p75__conformance__d1c1.json) |
| 110D-D-wid10L-doppler-shift-m75 | D.6.4 (no table) | 9600 | 300 s | **PASS** | 6 / None | [110D-D-wid10L-doppler-shift-m75__conformance__d1c1.json](records/110D-D-wid10L-doppler-shift-m75__conformance__d1c1.json) |
| 110D-D-wid10L-doppler-sweep | D.6.5 (no table) | 9600 | 3600 s | not run yet | | |
| 110D-F-19200VL-awgn | Table F-V | 19200 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-19200VL-poor | Table F-V | 19200 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-16000VL-awgn | Table F-V | 16000 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-16000VL-poor | Table F-V | 16000 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-12800VL-awgn | Table F-V | 12800 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-12800VL-poor | Table F-V | 12800 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-9600VL-awgn | Table F-V | 9600 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |
| 110D-F-9600VL-poor | Table F-V | 9600 | | GAP | | not run: Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver (no 2-ISB code under src/, tools/ or third_party/) |

## Partial gaps (the 3 kHz part ran; these parts did not)

- 110D-D-wid0L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-poor: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-poor: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-poor: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-poor: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-poor: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid0L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-sweep: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-sweep: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-sweep: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-sweep: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-sweep: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid11L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid11L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid11L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid11L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid11L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid12L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid12L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid12L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid12L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid12L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid1L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid2L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid3L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid4L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid5L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid6L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid7L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid8L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-awgn: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-awgn: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-awgn: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-awgn: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid9L-awgn: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-m75: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-m75: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-m75: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-m75: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-m75: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-p75: 6 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-p75: 9 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-p75: 12 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-p75: 24 kHz: m110d_tx and m110d_rx are 3 kHz only
- 110D-D-wid10L-doppler-shift-p75: 48 kHz: m110d_tx and m110d_rx are 3 kHz only
