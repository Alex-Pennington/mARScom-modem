# 918 · Both wrong decisions disappear from the winning path by step 697

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/048b8713544dd060ca49894bbe353ac13123aea7/SINDRI_BACKLOG.md)

**A temporary lead explains the [916 discrepancy](metric916-results.md).**
The rolling decoder commits bit 659 after input 693 and bit 661
after 695. At both steps the first-half intervention puts a path
that differs at both bits in front. After 697 the winning prefix has
both bits correct and never loses either again through 1919. The
earlier decisions cannot be withdrawn. This explains why comparing
only the two final byte strings missed the transition.

| Noise mask | First wrong index in best prefix at 693 | Best minus truth at 693 / 695 | Emitted errors MSB first |
|---|---:|---:|---|
| Original | 669 | −100 / −100 | None |
| First 90 | 659 | −142 / −142 | 658, 660 |
| Differing | 669 | −100 / −100 | None |
| Shared | 659 | −122 / −122 | 658, 660 |

Zero-based decoder steps. The winning final states at 693 and 695
are 63 and 31 in all four noisy arms. The paths leading to those
states differ. At 697 the best prefix under both adverse masks
still differs from truth at ten later bits. By 1919 each winner
matches the payload. The four intact arms remain exact. All eight
rolling payloads agree with the pinned C++ decoder. This tests
the [914](half914-results.md) interventions on one long cut. It
does not yet establish the short cut's survivor or a safe delay.

## Reproduction

Use [916 setup](metric916-results.md#reproduction) then run

```sh
python3 -B tests/sindri/90/prefix918.py "$D" "$CACHE"
```

Require [driver](prefix918.py) exit zero and exact table. Retain
the full prefix at each step using the native predecessor order,
subtracting truth costs without renormalization. Next capture the
unmodified final inputs for the short window and compare the
same steps with intact control and stock parity.
