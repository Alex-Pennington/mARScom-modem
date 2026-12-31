# SPDX-License-Identifier: GPL-3.0-or-later
"""#103 validation, aligned final bits and the 1102j width controls."""
from pathlib import Path
import subprocess
import sys

import numpy as np

from check1102l import check_row, compare, k, load, require


def symbols(exe, mode, payload, end=True):
    request = ' '.join(map(str, [mode, len(payload), int(end), *payload])).encode()
    raw = subprocess.check_output([exe], input=request)
    z = np.frombuffer(raw, dtype=np.complex64).astype(complex)
    blocks, rem = divmod(len(payload), 45 if mode == '600S' else 360)
    width = 36 if mode == '600S' else 288
    require(not rem and z.size == (blocks+1)*width*40 and
            np.allclose(abs(z), 1., atol=.0002, rtol=0.), 'symbol layout')
    return z


def aligned(cc, rc, exe, mode):
    # 1102d's five full blocks without EOM. The checker re-encodes with EOM.
    size = 225 if mode == '600S' else 1800
    payload = bytes((101*i+119) % 256 for i in range(size))
    altered = payload[:-1] + bytes([payload[-1] ^ 128])
    clean = symbols(exe, mode, payload, False)
    width = rc.block_layout(mode)[1]
    stop = 5*width*40

    def encode(data):
        return symbols(exe, mode, data)

    require(np.array_equal(clean[:stop], encode(payload)[:stop]), 'reference differs before flush')
    received = k.j.h.sample(rc, clean, False)
    for claim in (payload, altered):
        r = compare(cc, rc, mode, received, claim, encode, False)
        yield (mode, claim != payload), r, payload, claim


def clipped(cc, rc, exe, lines):
    # The signal ends before all the last physical block's observations.
    # The prior checker partitioned it into shorter windows and granted credit.
    payload = np.random.default_rng(11021000+lines).bytes(45*lines)
    altered = bytearray(payload)
    altered[-45] ^= 1

    def encode(data):
        return symbols(exe, '600S', data, False)

    clean = encode(payload)
    for restored in (False, True):
        z = k.j.e.isolate(rc, clean, (lines-1)*36, (2,) if restored else ())
        received = k.j.h.sample(rc, z, False)[:(35*lines+1)*40*rc.SPS]
        require(rc.frames_held(received, 0, 40) == lines*35, 'wrong cutoff')
        for claim in (payload, bytes(altered)):
            r = compare(cc, rc, '600S', received, claim, encode, False)
            yield (lines, restored, claim != payload), r, payload, claim


def check_clip(result, payload, claim):
    verdict, credit, real, _ = result
    require(not real and 0 <= credit <= len(payload)-45 and
            claim[:credit] == payload[:credit], 'credit crosses incomplete block')
    require(payload != claim or verdict == 'content not verifiable', 'exact clip not an abstention')


if __name__ == '__main__':
    cc, rc = load(Path(sys.argv[1]))
    exe = str(Path(sys.argv[2]).resolve())
    for mode in ('600S', '600L'):
        for key, r, truth, claim in aligned(cc, rc, exe, mode):
            print(key, r, flush=True)
            check_row(r, truth, claim)
    for lines in k.j.LENGTHS:
        for key, r, truth, claim in clipped(cc, rc, exe, lines):
            print(key, r, flush=True)
            check_clip(r, truth, claim)
