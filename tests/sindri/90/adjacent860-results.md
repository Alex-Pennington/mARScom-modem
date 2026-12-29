# 860 · Substitution creates 29 new wrong bits on rejected inputs

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c3019f71acf26b84a9475e7fb3a1e25694f491fd/SINDRI_STATUS.md)

**Reject unrestricted sign substitution.** On the two [844](edge844-results.md)
noise replacements, flipping opposed signs in blocks 7 and 8 reduces
total errors from 93 to 66 while introducing 29 new wrong positions.
None were in passing records under the recorded flags. The native
messages were rejected. This is a diagnostic integrity failure with
no demonstrated new wrong delivery. No new receiver candidate.

| Seed | Stock | Change 7 only | Change 8 only | Both | New / removed with both |
|---|---:|---:|---:|---:|---:|
| 8440101 | 47 | 34 | 47 | 34 | 14 / 27 |
| 8440102 | 46 | 33 | 46 | 32 | 15 / 29 |

The four scaled and pure controls retained exact bytes in every
contrast. Block 8 alone changed no decisions, yet changing it
together with block 7 altered the 8440102 total. Compare individual
positions before assuming effects are additive. The [858](transfer858-results.md)
known-block result remains insufficient. Keep unresolved 150S
corruption open for a test of evidence available before release.

## Reproduction

Use the [844 logs](edge844-results.md#reproduction) and run

```sh
bash "$p/adjacent860.sh" "$d/build831"
python3 -B "$p/adjacent860.py" "$d/build831" "$d/844" "$d/soft844"
```

The [observer](adjacent860.sh) records the individual repeats from
both blocks. The [checker](adjacent860.py) binds PCM, native soft
histories, payloads, paired flags and individual repeat sums before
testing the three substitutions. Require exact counts including zero
errors in passing bytes. No post-edit gate or real-time claim.
