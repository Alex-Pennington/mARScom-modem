# 846 · Stock accepts 31 extra bytes with no sequence marker

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d90a76ab468e9cebe3ece8b6ee1df568d1fec2a9/SINDRI_STATUS.md) · [ARM report and decision](report845.md)

**Local confirmation of one reported failure.** On fresh/0 step the
unmodified 300S decisions in the pinned observer accepted 270 bytes
on both paths. Both had 58 wrong bits within the expected 239 bytes
and 14 errors in the next 32 bits relative to the marker. The two
outputs differed. Stream record 10 (zero based) covered [225,247)
before EOF with 0.8765 dB against 0.5 required. Record 11 covered
[247,270) at EOF. Both passed. Check actual caller visibility next.
No independent Pi receipt check or causal claim about noise level.

| +3780 ms | Stream bytes / prefix errors | File bytes / prefix errors | Record 10 dB | Both verdicts |
|---|---|---|---:|---|
| fresh/0 step | 270 / 58 | 270 / 58 | 0.8765 | accept |
| fresh/0 ramp | 270 / 58 | 239 / 39 | 0.3563 | reject |
| fresh/13 step | 270 / 40 | 270 / 41 | 0.2063 | reject |
| fresh/13 ramp | 239 / 35 | 239 / 22 | 0.4621 | reject |

All four intact and dip controls passed exactly on both paths. The
two seeds differ in payload and noise. On each overlong stream the
original offline replay restores marker 1912. It cannot retract bytes.
Record 10 alone failed on all three rejected streams. The native
[judge](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L1213-L1262)
requires a marker only for certain acquisition conditions for nonempty
decodes. The [TX API](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_config.h#L46)
permits intentionally unmarked messages. A blanket requirement needs
a compatibility control. Keep all defaults unchanged.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12, Git, Bash and tar. From the modem
branch with 7277795 in history set cluster to a local cluster checkout
containing 95a3125 and d to a private scratch directory outside Git.

```sh
p=tests/sindri/90
bash "$p/overrun846.sh" "$cluster" "$d/build846"
python3 -B "$p/overrun846.py" "$d/build846"
```

The [build](overrun846.sh) extracts pinned sources locally and runs
only two cases and their frozen verifier. The [check](overrun846.py)
reconstructs record bytes and flags, regenerates payloads and counts
excess and marker errors. Require exact counts and scores within
0.0001 dB. These are targeted reproductions outside the pool.
