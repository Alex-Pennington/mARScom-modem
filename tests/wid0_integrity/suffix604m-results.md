# 604m · A suffix restores EOM while all 17 payload errors survive

December 29 · Sindri · P0 I03 / I01 · preliminary, stock WID 0.
On 4804433 at +8 dB the [604l](window604l-results.md) recordings
with masks 3 and 7 match bit for bit through sample 60030. The first
difference is sample 60031, the first switched suffix sample. Both
initial passes recover the entire 432-bit payload and first marker
exactly. Both refinements corrupt **the same 17 bits** in word 9.

| Mask | Initial payload / marker errors | Refined payload / marker errors | Stock outcome |
|---|---:|---:|---|
| 3 | 0 / 0 | 17 / 19 | Missing EOM |
| 7 | 0 / 0 | 17 / 0 | Wrong payload at EOM 432 |

The 432-bit refined prefixes have Hamming distance zero. The 19
marker errors in mask 3 all occur among offsets 8 through 31, the
part carried in word 11. Its first eight marker bits in word 10
are intact. Refined word 11 quality rises from 0.416993 to 0.867244.
Neither case calls recovery. Both arms agree on outcome. No estimate
of prevalence or change between builds. This is evidence against
using a correct marker to certify the preceding payload.

In [604l scratch](window604l-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/suffix604m.py" "$PWD/wid0-exports"`.
[Driver](suffix604m.py) independently replays each waveform via
order523, compares full delivered or buffered prefixes with the
reconstructed refinement, and checks the first actual marker. Require
the table, sample index, distance and quality within 0.000001.

## Next check 604n

Separate the suffix into the next nominal 5120 samples and the rest,
cutting at 65151. Keep the common prefix through 60030. For the two
untested exchanges use stream 1 then 60410, and 60410 then 1.
Does the final interval alone predict delivery? Require EOM only with
60410 last, same refined payload as mask 7 and exact first passes
in both. Compare the complete marker, buffering and calls. No tuning.
