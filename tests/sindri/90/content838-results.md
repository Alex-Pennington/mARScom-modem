# 838 · Low power alone cannot identify useful data

December 29 · Sindri · P0 I22-L · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/20db4ba0ddb926ff228c85346933ba77d753fc58/SINDRI_STATUS.md)

**Reject this trigger alone.** The two-frame test fired promptly on
all four scaled mixtures, all four level-matched clean windows and
all four windows replaced by noise. Both stream arms rejected every
replacement at record 7 with the sequence marker intact. The gain
trial introduced 79 newly erroneous bit positions across those rejected
replacements. None were in passing records. No change to acceptance.

| Shifted windows | Stock stream exact | Gain stream exact | File exact | New wrong accepts vs stock |
|---|---:|---:|---:|---:|
| Scaled mixture | 3/4 | 4/4 | 3/4 | 0 |
| Clean | 4/4 | 4/4 | 4/4 | 0 |
| Replacement | 0/4 | 0/4 | 0/4 | 0 |

On early 8370102 scaled, stock stream and harness file accepted
the same 16 wrong bits. Trial stream corrected all 16. The unchanged
file path did not. The one gain, zero losses and zero new wrong
accepts here do not clear the [full-level regressions](half835-results.md).
Two reused seeds, timings paired. This is localized replacement inside
a valid message, outside the #100 primary design.

## Reproduction

Use the [837 setup](low837-results.md#reproduction). The [paired check](content838.py)
keeps the surrounding signal and replaces 28,800 samples with the
clean block or just the same Gaussian draws scaled to the mixture
energy within 0.01%. All four retained scaled trajectories matched.

```sh
python3 -B "$p/content838.py" "$d/build831" "$d/837" > "$d/838"
python3 -B "$p/check838.py" "$d/838"
```

[Score](check838.py) requires distinct inputs and reports passing wrong
records separately from wrong bits in rejected records. Expect the table
exactly and specific False. Next split the same duration of replacement
evenly across adjacent interleaver blocks to test quality and integrity
when neither block loses most of its frames.
