# 635 — independent adjacent-boundary reproduction of false EOM and missing terminal record

Frozen at 35bffcda4f01223c8d1a66abd611dca790ab2679: [protocol](ending635-plan.md), [driver](ending635.py). Linux x86_64 GCC14.2.0/Python3.12/NumPy2.3.5, current native tree dcce5acb9f4058e875facc245b8282bd4a29d087. 10 unique waveforms (two independent seeds × five physical arms), 20 matched chunk rows at 479/4096 samples: all 20/20 native/instrumented full report, block records, return code and hashes identical. All 10/10 same-WAV chunk pairs return identical final and concatenated-record data hashes and lengths. No offline fallback. No paced live result.

Actual results in both seeds and both chunks:

| Native TX intent | pre-judge bytes / trailing zeros | true marker | final success / detected EOM | final and record bytes | missing / extra bits vs 134 B | already emitted / nb | last / block EOM |
|---|---|---:|---|---:|---|---|---|
| legacy 38 trailing user zeros | 135 / 39 | -1 | 1 / 0 | 135 | 0 / 8 | 2 / 3 | 1 / 0 |
| legacy 39 | 135 / 40 | -1 | 1 / 1 | 95 | 312 / 0 | 2 / 3 | 1 / 1 |
| legacy 43 | 135 / 44 | -1 | 1 / 1 | 91 | 344 / 0 | 2 / 3 | 1 / 1 |
| legacy 44 | 135 / 45 | -1 | 1 / 1 | 90 | 352 / 0 | 2 / 2 | 0 / 0 |
| genuine marker 44 | 134 / 44 | 1072 | 1 / 1 | 134 | 0 / 0 | 3 / 3 | 1 / 1 |

No wrong overlap on any final or concatenated records; all bytes and bit counts directly scored. Actual native early emit on all 20 rows: index0 through45, index1 through90, before EOF, both chunks. Before legacy finalizer queue empty (records already taken by client). With 43 trailing user zeros, one-byte terminal record produced; with one more legitimate zero, final length reaches 90, nb equals S.emitted, final loop does not produce any last/EOM record, despite success+heuristic EOM in final DecodeResult. Thus 2/2 unique adjacent-boundary failures, four correlated chunk rows. All 20 concatenated bytes equal final here: absence of terminal record does not require different lengths (633/634 had 90 vs 45). Modern true marker reports terminal in earlier stream_emit branch and preserves all 44 zero bytes. Heuristic threshold flip independently reproduced at 39 vs 40 decoded trailing bytes; not a noisy demodulation or quality failure, no fallback.

**Decision:** confirmed stream block contract and heuristic attribution as two linked effects. No fix from increasing confidence, changing chunk size, or guessing payload length. Existing legacy zero-marker semantics and native padding obscure length; removing trimming globally, manufacturing last/EOM without provenance, or suppressing all no-marker prefixes would change documented compatibility. P0 I06 remains open; next research-only terminal-event provenance/explicit length-contract options after independent legacy interop evidence (and explicit policy if changing semantics is contemplated). No passing DSP candidate, no Pi job, no production/default change. Advance specific W0/R05 6320101 pre-word entry attribution while that compatibility evidence is unavailable.
