# WID 0 SHORT · seed 4730005

**Keep the alternate boundary check and factor 2.** In this one synthetic diagnostic, removing the boundary check increased stock payload errors from 18 to 33. The predictive check P rejected both new changes, retaining 18 errors. Both arms and endpoint lock L still delivered a wrong message at the correct EOM bit 440. No fresh efficacy claim.

## Mechanism

Zero-based blocks 3 and 4 met the recovery quality window [0.25, 0.32) but the alternate correlation lost to the normal correlation at the last Walsh symbol. Removing only that admission requirement let both reach search. Both builds estimated the same signed secondary delay of −10 samples. Its magnitude matches the rounded injected spacing at 9600 Hz. This does not establish exact channel estimation.

| Block | Quality | Alternate minus normal amplitude | First / refined errors | Correct rank if admitted | Nearest list / top eight distance | Stock errors after relaxed search | P advantage |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.2625042 | −5.3974882 | 21 / 13 | absent | 11 / 17 | 17 | −0.01916993 |
| 4 | 0.2523219 | −2.1015877 | 15 / 5 | absent | 5 / 12 | 16 | −0.03249246 |
| 5 | 0.2873156 | +6.0136810 | 18 / 19 | 1 | 0 / 0 | 0 | +0.05263165 |

Each ranked list contains 1,536 trellis entries plus the refined word, with possible duplicates. Neither missing reference is reachable by changing up to two bits of a top-eight parent. After winner selection the diagnostic separately scored the transmitted word without entering it into the list.

- Block 3 reference scored 0.12341077 versus the selected 0.11600848. Candidate generation prevented an available scoring advantage.
- Block 4 reference scored 0.09352302 versus 0.09369808. Even adding the reference as an extra final competitor would lose with the existing scorer.
- Block 5 reference won at 0.12768719, up from 0.08984698 for the refined word. P accepted the full repair.

**Next diagnostic.** Compare first-pass and rescored trellis lists for coverage on blocks 3 and 4. Separately evaluate whether a held-out scorer ranks the true block 4 above the admitted wrong winner. Keep the reference strictly diagnostic. Require independent paired validation with single-path and null controls for any receiver rule.

## Reproduction

Use tests/wid0_integrity through 0517e202084313574da5d87490b097dd0d9bc386 plus seed473_probe.py. In the original private [pass study](pass-results.md) scratch directory use the predictive and eom-trace builds and pass473.jsonl. The script checks the archive SHA-256, matches the entire selected archived trace, then compares the instrumented baseline with the original for status, metadata and bytes before changing the boundary condition. Python 3.12.16 with assertions, Linux x86_64, g++ 14.2.0 C++17 -O2. Seed 4730005, dual fading at 0.5 Hz, 1 ms delayed tap at +6 dB, −3 dB SNR in 3000 Hz, +75 Hz and +20 ppm, 300–2700 Hz bandpass. No changes to pool workers or defaults.

```sh
# Set scripts to the absolute tests/wid0_integrity directory.
PYTHONPATH="$scripts" python3 "$scripts/seed473_probe.py"
```
