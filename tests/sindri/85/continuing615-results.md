# 615/615b — Held data after an early EOM: positive continuation, not proof of message identity

**Decision: reject the held-data/terminal-marker test as a first-burst admission or veto rule.** An actual complete later data block can carry compelling evidence beyond the native early EOM, including in fresh Poor fading, but deliberately aligned orphan coded data after a legitimate short transmission also passes perfectly. One fresh clean wrong-length case fails the frozen test. Do not promote the shadow result or weaken any existing guard. No new candidate, no regression; existing modem #85 opt-in remains separate.

## Falsifiable test, fixed before observations

Public checkpoint `13d5bfa865696e8f32bd9ed500e1f9e6cab7a03b`, native C++17 GCC 14.2.0 -O3, Python 3.12.16, Linux x86_64. Apply the existing public `current.patch` to a scratch copy only, enable buffered probe mode, and pair the same receiver with trace off/on. Compare every non-timing report bit for bit. Select a same-start, variant-zero, 6400S first that had native EOM and one selected block. In a third, separately scored *shadow* invocation, keep processing only one full additional block past the selected extent, subject to native mode, loss, and input boundaries; no shadow report is delivered or replaced. Native A and B3 observations are dump-only. B3 may have processed additional observations which the native early marker prevented from being selected.

The new discriminator operates on subsequent **data**, not probe confidence or mode signs. Hold a deterministic pseudorandom eighth of physical data-symbol positions (285 of 2,304; 1,140 coded bits) out of the FEC decode. Decode the remaining LLRs, re-encode, and score only held LLR signs/weights. Before seeing outcomes freeze >=75% held LLR coverage, <=3% held hard disagreement and <=1% held weighted disagreement, a decoded 32-bit EOM and **zero fill after it within that block**. Receiver adaptation/DFE still sees all samples, so this is not an independent channel estimate, codeword CRC, independent transmitter, or evidence of message intent. A/B stages are not independent trials. No missing observation is scored as a negative.

Four fresh seed clusters in 615, then six separate seeds in 615b with unchanged mask/cuts. Each has a true short, a two-block earlier-marker payload, and an ordinary two-block payload. The transmitted first-block symbol stream of the true short and early-marker long is bitwise equal (checked before each decode). Native sample count fixed across twins; same-seed fading/noise, common early segment for noise calibration. Use AWGN, Good, Moderate, Poor; real same-mode successors, truncated modulated decoys and pure-noise tails. Two additional predeclared AWGN/Good orphan cases remove the preamble and first block of an **unrelated** two-block TX and join its late data block at the next nominal frame grid after a true short (independent pulse-shaped renderer, remove only terminal filter extension). Orphan interference is deliberately aligned and not a protocol-valid next burst; it challenges waveform-to-message identity, not field prevalence. Native TX uses normal EOM plus zero fill; embedded-marker fixtures intentionally exercise ambiguous data semantics.

## Measurements

All 30/30 trace pairs have byte-identical full output, including bytes, lengths, gate, block reports and input/reference hashes. All 20 one-block selected early EOM rows obtained a bounded shadow invocation; four short rows had full subsequent data blocks, six did not. No forced mode or source changes in the regular path. A parser initially rejected an empty report in the 615 decoy control; corrected only the minimum field count, resumed missing invocations with the identical frozen binary and kept already-completed pairs. 615b starts afresh with corrected parser.

| Actual first | Exact first /10 | Clean exact /10 | Clean wrong /10 | Observed next A/B3 block | Qualified A/B3 |
|---|---:|---:|---:|---:|---:|
| True short | 9 | 7 | 0 | 4/4 | 2/2 |
| Earlier-marker long | 0 | 0 | 7 | 10/10 | 5/7 |
| Ordinary long | 9 | 5 | 0 | not applicable | not applicable |

Real following: 3 clean exact across 12 real same-mode successor inputs (all three 6150101 arms); no other clean extra or wrong following. No delivery gain/loss between normal/trace; no shadow delivery claim. Seven newly tracked clean wrong firsts are correct shortened prefixes, all intentionally early-marker fixtures; no change to receiver or estimate of frequency. Ordinary/short 6151104 unclean firsts are not wrong accepts.

| Seed | Early wrong clean bits / true | A next held hard / soft, qualifier | B3 next held hard / soft, qualifier | B3 next true bit errors |
|---|---:|---|---|---:|
| 6150101 | 312 / 7,832 | 0 / 0 yes | 0 / 0 yes | 0 |
| 6150103 | 1,072 / 8,544 | 0 / 0 yes | 0 / 0 yes | 0 |
| 6151101 | 1,072 / 7,488 | .491 / .4798 no | .0044 / .0003 yes | 0 |
| 6151102 | 832 / 7,232 | .530 / .5290 no | .028 / .0120 no | 48 |
| 6151103 | 1,152 / 7,488 | 0 / 0 yes | 0 / 0 yes | 0 |
| 6151105 | 304 / 8,632 | 0 / 0 yes | 0 / 0 yes | 0 |
| 6151106 | 912 / 8,864 | 0 / 0 yes | 0 / 0 yes | 0 |

B3 qualifies 6/7 clean wrong firsts (4/5 disjoint holdout); A 5/7. All 7 qualifying true continuation B3 words are exact to the generated second block, including the unclean first 6150102. Both 6151105 and 6151106 **legitimate clean exact short** twins also qualify the subsequent orphan block at **zero held errors, marker 1,096, zero fill** in A and B3. This would veto two legitimate clean shorts if treated as proof of continued first message, or deliver unrelated data if promoted. Two natural full short shadows fail; six missing have no validated continuation score. Even perfect post-EOM FEC/marker consistency does not establish first-message identity. The orphan test is enriched/constructed (not a random interference false-accept probability); the ordinary real-successor controls do not show a qualifying false continuation.

## Decision and next test

Leave 27 research residuals (26 wrong, one veto) plus original seven frozen primary cases open. Maintain the 49/25/21 probe/direct/stock identities as frozen acceptance requirements; they were not rerun because the diagnostic failed before candidate validation. No ARM/live/independent-transmitter/full interoperability/cost check or new ARM submission warranted. Distinct next C85: review protocol framing/EOM escaping or authenticated payload length evidence using public specifications and exact fixtures; separate in-band marker ambiguity from payload corruption. Test a demonstrably independent framing invariant against same-prefix true short with legal successor, orphan, actual long with early marker, and genuine short with noise; if no on-air invariant exists for arbitrary data under existing protocol, document identifiability boundary and investigate safe application-layer framing without modifying production or claiming backward interoperability. Continue W0 bounded secondary attenuation first, rather than retune held-data cut.

## Reproduction

Public native sources and deterministic synthetic generators only; no recording or raw trace in Git. From fresh checkout at report commit:

```sh
o=$(mktemp -d)
python3 -B tests/sindri/85/continuing615.py --root "$PWD" --out "$o/first"
python3 -B tests/sindri/85/continuing615.py --root "$PWD" --out "$o/first" --summarize > "$o/first.jsonl"
python3 -B tests/sindri/85/continuing615_holdout.py --root "$PWD" --out "$o/hold"
python3 -B tests/sindri/85/continuing615_holdout.py --root "$PWD" --out "$o/hold" --summarize > "$o/hold.jsonl"
```

Require 30 trace identities; counts and exact word/marker identities above, rounded held BER within 1e-4 on equivalent build. Channel RNG draw-order parity still R14; do not compare same seed as an identical cross-architecture waveform absent hashes. Only ordinary RX results count as deliveries.
