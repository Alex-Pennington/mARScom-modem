# 874 · Four strong WID 0 wrong outcomes require at least three tasks and two lengths

December 29 · Sindri · P0 I20 / W39 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/55f4acee7788b8235afe60cee0bfaf070981f397/SINDRI_STATUS.md)

**Controller counts only.** The [+8 dB rows](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
contain four distinct cells with one wrong delivery each for stock,
P and L on the same row. This says nothing about whether their wrong
payloads agree. The [worker](pool_worker.py) puts eight disjoint seeds
in each platform cell, four per execution order. Across the 4,096
possible assignments of those wrong outcomes, they occupy three
or four platform-specific tasks and two to four intended byte lengths.
From zero to all four could run P first. Neither one task nor one
payload length can explain all four. A common failure mechanism is
still possible. These are bounds, not probabilities.

| Platform | Delay ms | Power dB | Band Hz | Offset Hz | E/W/M | Opposite sign | Other platform | Both changed |
|---|---:|---:|---|---:|---|---|---|---|
| ARM64 | 0.5 | −6 | 300–2350 | −75 | 7/1/0 | 8/0/0 | 7/0/1 | 8/0/0 |
| ARM64 | 0.5 | 0 | 300–2700 | −75 | 6/1/1 | 7/0/1 | 8/0/0 | 7/0/1 |
| ARM64 | 1 | +6 | 300–2700 | −75 | 7/1/0 | 8/0/0 | 8/0/0 | 8/0/0 |
| x86_64 | 1 | 0 | 300–2350 | +75 | 7/1/0 | 8/0/0 | 8/0/0 | 8/0/0 |

The +75 Hz offset always includes +20 ppm and −75 Hz includes
−20 ppm. These controls change seeds too. Across all 54 strong
settings per platform, ARM64 −/+ totals were 205/3/8 and 212/0/4.
x86_64 gave 208/0/8 and 206/1/9. The last three columns above were
selected after seeing strong outcomes. No causal or rate inference.

## Reproduction and limits

Save the body of comment 8020589229 outside Git. The [audit](strong874.py)
uses the [726 CSV digest](bridge726-results.md), then the public
roster. The worker, generator, predictive panel and channel header
matched the [CI source](https://github.com/Alex-Pennington/mARScom-modem/tree/cfe6fb9130ac96556e3358390fef26f396f9be6f)
by Git blob identity. Python 3.12, GCC 14.2, Linux x86_64.

```sh
cd tests/wid0_integrity
python3 -B strong874.py "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest -v test_strong874 test_bridge726 test_pool_gate test_payload_audit
```

Eleven tests passed. [Tests](test_strong874.py) include all 32
possible lengths against the C++ generator and invented margins.
The audit prints possible batch numbers and zero-based row indices,
25 distinct platform tasks in batches 0648–0673. None is the
reported ARM retry or an x86 carry-over. No identity is established.
The [private gate and bridge procedure](bridge726-results.md#private-verification-still-blocked)
must still precede any receipt-level finding. Preserve both vetoes
and factor 2. No worker invocation, changed defaults or submission.

Next use the four settings above on the disjoint weak primary rows.
Freeze the comparison to the opposite sign on the same platform
at each SNR, with other-platform results separate. Exclude the
pilot. Require a higher stock wrong fraction in every SNR stratum
and on both platforms before treating this as a transferable lead.
Check missing and exact counts, and report L separately.
