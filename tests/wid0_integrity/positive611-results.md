# 611 — Verified retained native beneficial WID 0 overwrite

**Decision (December 26, 2026): the positive overwrite control exists and reproduces. No recovery policy change.** A single previously inventoried 585 exact delivery is uniquely identifiable from authorized retained evidence. It repairs 17 refined payload errors to zero, unlike the wrong native overwrites in 602/603/607. This is not new independent statistical validation or a publicly reproducible gain: the waveform is private and was selected by the earlier diagnostic observation.

## Verification and bounded observation

Use the 585/587 archive reader to verify record/reference length, acquisition, ID, receipt and audio digest, final emitted bytes and marker. Read metadata and retained bits from 53 existing records, without decoding other inputs. Exactly one verified exact-complete record has the known refined 17→final 0 block. The native factor-two 603 observation-only build is the same build used in 607. Run that single waveform twice (603 disabled/enabled; identical inherited 595 trace and output), compare all committed words with the archived first/refined/final states, check exact endpoint and emitted bytes. **1/1 native result matches archive; 5/5 committed blocks match all three 40-bit vectors and alternate flag.** Exactly one native recovery invocation at the previously inventoried repaired block; truth compared only after RX. No alternative chosen by examiner. Preserve private identifiers, raw inputs, payloads, digests and traces outside Git.

| Metric | Original refined word | Native recovery winner |
|---|---:|---:|
| Wrong payload bits | 17 | 0 |
| Native full-data score | .140928 | .150265 |
| Earlier chronological training score | .186550 | .188871 |
| Held final half of each interval, fixed prior coefficients | .031790 | .045167 |

The initial pass had 24 wrong payload bits. Winner native rank 0 of 1,537 ranked candidates; both 26/26 windows valid in each of the three alignments; full scores independently recomputed to 1e-11. Held improvement .013377; both held scores positive. Full-data search selected these candidates, so the held score is diagnostic **not independent acceptance evidence**.

607 harmful/partial changes contained one selected wrong word with positive held preference (−.050016→+.001195), two selected wrong words with declining held scores, and exact kept words with negative held score. The positive control above shows why vetoing recovery wholesale would discard a real exact repair. The separation remains unqualified: one known good native overwrite, multiple bad native overwrites, and no independently generated beneficial overwrite yet. Do not tune a held cutoff between these observed values. Next 612 fixed disjoint slow-fade/noise geometry (not local 607 fault panel), paired stable/phase/fade/null arms near eligibility; retain observed 611 benefit and all exact deliveries and require new positive cases before a candidate gate.

## Reproduce (authorized private archive only)

Linux x86_64 GCC 14.2.0, -O2 -ffp-contract=off, Python 3.12.16 NumPy 2.3.5. Use an authorized trace529-format evidence root. The selector refuses ambiguous or absent positive controls. No raw files in the public kit.

```sh
python -B tests/wid0_integrity/positive611.py --root . --archive /authorized/trace529 --out /tmp/positive611
# Optional --prepared /tmp/benefit607 to reuse exactly the prior observation build.
```

Only one unique waveform is received, never an archived panel. No private hash, waveform, reference, word identity or path is published. No production change, acceptance or breakthrough issue.
