# 1102u · Do undipped controls clear all four block checks?

Sindri · December 31 · I28 / I07 · [frozen comparison](https://github.com/Alex-Pennington/mARScom-modem/commit/0dcbadcd7e9545b022f4b7cb9c517404e1808e96)

## Decision

**No.** Removing the dip cleared the affected block on all four
retained truths but restored only one complete approval. In three
cases another block still lacked power. On eight fresh signals
six undipped truths passed and two still lacked power in block 3.
Both observation sets use the same checker. Changing the input
cannot establish a receiver gain or regression.

| Seeds | True whole, dip → flat | Altered whole | Altered partial crossing first changed byte, dip → flat |
|---|---:|---:|---:|
| 11034002/03/12/13 retained dip | 0 → 1 of 4 | 0 → 0 of 28 | 0 → 1 of 28 |
| 11035000–03 | 0 → 2 of 4 | 0 → 0 of 28 | 0 → 1 of 28 |
| 11035010–13 held out | 0 → 4 of 4 | 0 → 0 of 28 | 0 → 0 of 28 |

| Retained suffix | Unsupported blocks, dip → flat | Correct credited bytes, dip → flat |
|---|---|---:|
| 02 | 0,3 → 3 | 0 → 269 |
| 03 | 3 → none | 269 → 360 |
| 12 | 0,1 → 1 | 0 → 89 |
| 13 | 1,2,3 → 1,2 | 89 → 89 |

All 24 true inputs passed block fit and consistency. The dipped
11035013 true claim also lacked final-bit support. The last two
held-out undipped approvals cannot establish a general rate. Park
the four original power losses after cycle two. Reopen only with
independent support for every block and the end.

**Separate prefix failure.** On flat 11034012 the altered claim
with block 0 bits 0/3 changed got 89 bytes including wrong byte 0.
On flat 11035002 the altered claim with block 1 bits 342/345
changed got 269 bytes including wrong bytes 132 and 133. Both
affected blocks passed with one far data symbol. Their powers were
0.998195 and 0.995014. Both complete verdicts were unverified.
Partial counts bypass the whole-only vetoes. These are synthetic
claims at fixed timing without EOM. No spontaneous receiver error,
whole approval or newly enabled behavior is implied.

## Method and reproduction

Use the [1102t reproduction](probe1102t.md#reproduction) through
group 2 for a new checkout. Keep its variables and output for
the [runner](twins1102u.py) and [tests](test_twins1102u.py).
On this host the previous records were audited and their dipped
waveforms regenerated for hash checks only. No repeated dip scoring.
For each fresh seed use 8 dB and the same payload, filtering and
noise in both arms. Center the 1102t dip at 12% on even seeds
and 65% on odd seeds. Run the eight fixed claims per signal using
the unmodified baseline, including both whole-only vetoes.
Block, byte and bit indices start at zero. Claims on one seed
are dependent. Linux x86_64, GCC 14.2 and Python 3.12.16.

~~~sh
out=$(mktemp -d)
for g in 0 1 2
do
  python3 -B "$p/twins1102u.py" "$d" "$d/control" "$d" "$out" "$g"
done
(cd "$p" && python3 -B -m unittest test_twins1102u test_probe1102t test_support1102s test_qpsk1102r)
~~~

Expect 20 new files and four audited prior records. CPU for fresh
claims was 4.616 s dipped and 5.241 s flat, excluding generation,
diagnostic peaks on refusals and children. New retained flat controls
took 2.568 s. Peak RSS 124,944 KiB. No RF, ARM or dB claim.
