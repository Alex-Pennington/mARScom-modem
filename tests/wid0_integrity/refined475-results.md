# Refined recovery on SHORT boundary rejections · December 23, 2026

**Reject the unguarded rule. Keep factor 2 and normal admission.** This diagnostic is separate from Sindri study 01.

On development seed 4730005, opening the boundary exposed two missing candidates. First-pass lists of 1,536 paths came no closer than 11 and 9 bits on zero-based blocks 3 and 4. The refined lists contained each reference once. The ordinary score selected the correct refined-list word on 3 and a 10-error word on 4. Held-out scoring selected both correct words. On 4 the reference scored 0.050049 versus 0.022503 for the unchanged word and −0.009989 for the old relaxed winner. Both lists contained the block 5 repair. Truth was used only for evaluation.

The experimental arm retains stock where the alternate boundary wins. Otherwise at eligible quality and nonzero measured delay, it considers refined trellis entries beating the initial ordinary score and chooses the highest held-out score only if better than unchanged. No truth input. It changed two blocks and restored the 440-bit exact message on 4730005, previously wrong with 18 errors.

## Fresh screen

Eight matched groups 4750001–4750008. Within each group the four modes share a seed. Each arm received identical audio. No inference from the selected development case.

| Mode | Exact retained | Missing retained | Exact to missing |
|---|---:|---:|---:|
| Dual −3 dB | 6 | 1 | 1 |
| Dual +8 dB | 8 | 0 | 0 |
| Single −3 dB | 5 | 3 | 0 |
| Filtered noise | 0 | 8 | 0 |

Zero exact gains, zero new wrongs, zero noise accepts. Two extra searches, one override. Total arm thread CPU 40.848 s stock and 43.009 s experimental (+5.3%, single screen). No deployment cost claim.

On 4750003 stock delivered exactly at bit 104. The experiment lost EOM despite acquisition and identification. Both decode orders reproduced this. The raw returned buffer differed in the final partial payload block. Missing EOM remains missing. Next trace whether the overwritten word spans the terminator and compare stock endpoint preservation with the 4730005 repair. Require a separate fresh panel before any claim.

## Reproduce

Use the private scratch inputs and predictive build from [seed473-results.md](seed473-results.md) with scripts through b10e400b11aaa36dc511cfe0c8b7ed46f17e2ed0. Run with assertions enabled and a fresh refined475 output path.

```sh
python3 coverage473.py
python3 refined475.py
for order in 01 10
do
  refined475/test 4750003 short -3 75 20 0.5 -6 300 2700 dual "$order"
done
```

Keep stdout and receipts private. First screen row is development. Subsequent rows give parameters, stock and experimental labels, extra searches, overrides, thread CPU ns and byte difference.
