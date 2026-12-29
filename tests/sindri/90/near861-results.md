# 861 · Two near-marker payloads stay unmarked through replay

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/812c0d9bb9107eb765ebfe7fe5bd1d353d046a6e/SINDRI_STATUS.md)

**No false ending observed in this narrow challenge.** Place a copy
of the 32-bit EOM with one bit reversed at bit 1912 in a valid
269-byte unmarked 300S transmission. Use the first bit on 8610101
and the last bit on 8610102. Leave the remaining random bytes in
place. Both native paths rejected both +3770 ms steps at sigma 9000
and accepted all four intact and dip controls exactly with expected
padding. All remained unmarked.

| Seed | Stock stream / file errors | Native stream distance from marker | Errors at feed 11 before / after | Flushed replay errors |
|---|---|---:|---|---:|
| 8610101 | 74 / 74 | 15 | 69 / 0 | 0 |
| 8610102 | 79 / 79 | 18 | 73 / 0 | 0 |

The original replay restored the one-bit difference without inventing
a marker, changing earlier records or introducing new errors. No control
action. No delivery gain. These are two fresh payloads with different
noise draws. Neither directly tests the ability to distinguish a real
end from a one-bit neighbor followed by the same zeros.

## Reproduction

Use the [850 setup](unmarked850-results.md#reproduction).

```sh
python3 -B "$p/near861.py" "$d/build846" capture "$d/build847" > "$d/861"
python3 -B "$p/near861.py" "$d/build846" "$d/861"
```

The [test](near861.py) passes explicit payloads to the
[generator](unmarked850.py) and [flush comparison](tail859.py).
Require the exact table and one-bit control distances. Next hold
the prefix, noise and zero tail fixed against a real marked twin.
