# SHORT recovery after stock EOM · 23 December 2026

**Keep factor 2 and stock admission.** The unguarded rule remains rejected. Deferring extra search until the stock marker is known separated two selected cases. No fresh delivered message exercised a new override. This cannot qualify an improvement. Offline diagnostic, independent of the frozen Sindri endpoint study.

## Correction to refined475-results.md

The apparent final partial payload mismatch on 4750003 was a comparison error. A 24-bit fragment had been compared to a complete 40-bit word. The decoder emits a longer untrimmed buffer when no marker is detected. Comparing the bit streams before truncation found **zero changed payload bits**.

Bit offsets and block numbers start at zero. The fixture appends the 32 bits of 0x4B65A5B2 MSB first, then pads to 40 bits. The decoder accepts the first exact match. The probe verifies that each decoded stream reproduces the reported marker and returned bytes.

- 4750003, −3 dB, 0.5 ms at −6 dB. Stock found EOM at 104. The extra override changed block 3 (120–159), flipping four of the final 16 marker bits and eight padding bits. Replacing only the marker restored the first match at 104. Restoring only the payload left it missing. The ordinary and held-out scores improved by 0.004291 and 0.016756 despite this loss.
- 4730005, −3 dB, 1 ms at +6 dB. Block 3 and 4 overrides corrected all 18 payload errors, leaving marker 440 and padding untouched. Held-out improvements were 0.011749 and 0.027546. A minimum held-out improvement retaining both corrections would admit the destructive change too.
- Choosing the relaxed receiver only when both EOM flags and positions agree retained exact delivery on the first case and repaired the second. Agreement cannot protect earlier payload from an incorrect overwrite. Both cases are development evidence.

## Fresh diagnostic and subsequent implementation check

[span476.py](span476.py) used 12 new matched groups 4760001–4760012. Each group reused the seed across four scenarios. The 48 pairs are not 48 independent channel draws. All three decisions (stock, relaxed refined search, endpoint lock) agreed on delivery class.

| Scenario | Exact | Wrong | Missing |
|---|---:|---:|---:|
| Two paths −3 dB | 6 | 1 | 5 |
| Two paths +8 dB | 11 | 0 | 1 |
| Single fading −3 dB | 3 | 1 | 8 |
| Noise only | 0 | 0 | 12 |

No exact gain, exact loss, new wrong or noise acceptance. Both extra searches changed words on single-path 4760008, missing in both arms. Total instrumented thread CPU 59.635 s stock and 57.198 s relaxed. A single noisy measurement does not establish speedup. Lock uses both outputs. This screen did not qualify memory or latency.

[deferred476.py](deferred476.py) runs one stock decode per experimental arm, retaining refined observations for otherwise eligible blocks that lost the alternate boundary test. Search only whole words ending at or before the stock payload boundary and only with a measured nonzero delay. Recheck the first marker after edits and discard edits if it shifts. This differs from endpoint lock on partial words and missing messages. Internal confidence is still stock. Buffer growth, recomputed confidence and cost remain unresolved.

Seven selected checks included the two development cases, 4760008 and all four modes of 4760002. Deferral skipped the damaging search on 4750003, retained both successful repairs on 4730005 and skipped both missing-message searches on 4760008. In four additional disjoint groups 4770001–4770004, both arms returned five exact, zero wrong and eleven missing including four noise controls. Two blocks were queued but neither reached extra scoring. **No active fresh validation of the repair.** Avoid further blind small panels.

## Wrong deliveries with the same seed

Both wrong deliveries had the correct 240-bit endpoint on 4760002. Both passed the alternate boundary test, outside the new rule. [lists476.py](lists476.py) compared 1,536 distinct paths per pass after decoding, with the same six-bit rotation as the receiver.

| −3 dB | Block | Quality | Delay samples | Errors first / refined / stock | Closest first / refined list |
|---|---:|---:|---:|---:|---:|
| Dual 1 ms +6 dB | 1 | 0.254683 | −10 | 23 / 27 / 16 | 11 / 4 |
| Single fading | 4 | 0.286876 | 0 | 17 / 4 / 4 | 4 / 0 |

Dual stock recovery partially repaired the block. Neither trellis list contained truth. Single-path recovery was skipped because delay was zero, despite the correct word occurring once in the refined list. The matched +8 dB dual was exact and noise did not deliver.

**Next test.** For the single-path block rank the refined paths by a single-template held-out residual with no artificial second finger. Compare against the unchanged refined word and clean eligible blocks. Reject if the reference cannot win or a clean block is damaged. Keep labels outside selection. If viable, freeze before fresh paired single, dual and null controls. For the dual block separately test candidate generation against ranking using a diagnostic-only reference. No default changes.

## Reproduction

Baseline dd834b15beeab340f023c98a92ebd6372562e872 plus scripts through 7837b437d775d9aabe3d556b5a72a4efb5bd9ef0. Linux x86_64, g++ 14.2.0 C++17 -O2, Python 3.12.16 with assertions. Synthetic WID 0 SHORT, 9600 samples/s, 0.5 Hz fading, SNR referenced to 3000 Hz, 300–2700 Hz filtering, signed 75 Hz and 20 ppm offsets. Scripts specify per-group settings and arm order. Keep all logs and scratch builds private. From an empty private directory with SRC pointing to the absolute checkout root run

```sh
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build()' "$SRC"
python3 "$PYTHONPATH/span476.py" > span.jsonl
python3 "$PYTHONPATH/deferred476.py" > deferred.jsonl
python3 "$PYTHONPATH/lists476.py"
```

The first two span rows and first seven deferred rows are targeted. Exclude them from fresh counts. Span labels are stock, relaxed and locked. Deferred labels are stock and deferred. E/W/M mean exact, wrong and missing. CPU fields are thread nanoseconds. No raw evidence belongs in Git.
