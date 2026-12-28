# 634 — exact observational equivalence at no-marker boundary; legacy length loss

[Prospective protocol](ending634-plan.md), [generator](ending634.cpp), [driver](ending634.py) frozen at ed615d24150aa73829f79fe8becd3f93c75ae589. Documented command completed Linux x86_64 GCC14.2.0, Python3.12, NumPy2.3.5, native tree dcce5acb9f4058e875facc245b8282bd4a29d087. 14/14 native/trace non-CPU report, block, byte and return-code identities; 12 unique WAVs, two independent groups (dual truth labels for each shared cut). Raw bit comparison exactly equal over all 115,200 float samples per group (0/230,400 differences); cut WAV identical per pair, including same lead and silence. Genuine full legacy and modern waveforms differ beyond the selected boundary, so no claim of equality of complete transmissions.

Shared cut PCM WAV SHA256:
- 6340101: 7328f2376249a4134640aabd32f25116e4f93f9526d7c3182729de202e991cd2
- 6340102: b41ae0d0f49a02fd0bf178bb98095dadf39509f1de444987c8838d34c5226a83

Each row below is two independent seed groups. Final file and unpaced stream DecodeResult agree for both groups, not separate independent trials.

| TX intent and observation | Success /2 | True marker /2 | Heuristic-only EOM /2 | Final bytes / intended | Incremental stream bytes | Last/EOM block |
|---|---:|---:|---:|---|---:|---|
| Complete explicit legacy zero | 2 | 0 | 2 | 45/134 | 90 | absent |
| Complete explicit legacy ordinary | 2 | 0 | 0 | 135/134 | 135 | last, no EOM |
| True-marker short | 2 | 2 | 0 | 134/134 | 134 | last + EOM |
| True-marker long | 2 | 2 | 0 | 180/180 | 180 | last + EOM |
| Shared cut scored on legacy truth | 2 | 0 | 2 | 45/134 | 90 | absent |
| Same shared cut scored on long truth | 2 | 0 | 2 | 45/180 | 90 | absent |
| Noise only | 0 | 0 | 0 | 0 | 0 | absent |

All returned final overlaps exact; full legacy ordinary adds one padding byte, not exact, while full legacy zero loses 89 intended zero bytes (712 bits), shared cut loses 712 or 1,080 bits depending on independent TX truth. Actual pre-trim decoded 135 bytes / 90 trailing zeros / threshold 40 in full zero-rich legacy or shared cut, versus 135 / 1 in ordinary legacy. True short marker at bit 1072, all 89 legitimate zeros retained; true long marker 1440. 4/4 genuine marker controls whole exact with concatenated matching blocks. All four unique zero-rich markerless observations (two complete legacy, two shared cuts) emit two passing 45-byte non-last/non-EOM blocks, then final 45 bytes with detected EOM but no actual sequence. Two nulls empty with unsuccessful offline fallback; all signal cases zero offline stream fallback. No paced timing.

**Decision:** confirmed two independent exact observations cannot identify whether the intended burst was explicitly transmitted without EOM or was a standard longer burst cut at the measured interleaver boundary. External message length, genuine marker or additional actual observations distinguish intent, not stronger confidence in the same samples. Full no-marker application length cannot be guaranteed even for complete native TX. This is existing baseline exposure, no production change or verified breakthrough. Keep I06 P0 open. Additional separate API-contract risk (actual incremental 90 vs final 45 and missing terminal block) observed retrospectively on 633 as well; next 635 prospectively isolate the boundary at which finalizer has too few records to emit, with two new seeds and chunk controls. Do not propose removing old zero-ending support without independent interoperability and explicit semantics.
