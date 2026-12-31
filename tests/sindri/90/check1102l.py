# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent fixed-timing playback checks at the #103 merge. No receiver success inferred."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import marked1102k as k
from scope1102b import require

PINS = {'tools/content_check.py': '408ba9fa8063f67d71e95ae6dc73da6e43261447',
        'third_party/m110-modem/test/rx/reencode_check.py': '718a6b657c24a0599af16d034fec0406677585b2'}


def load(root):
    for f, sha in PINS.items():
        path = (root/f).resolve()
        require(subprocess.check_output(['git', 'hash-object', path], text=True).strip() == sha, f)
        sys.path.insert(0, str(path.parent))
    import content_check as cc
    import reencode_check as rc
    for module, f in zip((cc, rc), PINS, strict=True):
        require(Path(module.__file__).resolve() == (root/f).resolve(), 'wrong import')
    return cc, rc


def parse(cc, report, claim, mode, eom, strict):
    proc = SimpleNamespace(returncode=0, stdout=report)
    rec = dict(mode=mode, start_s=0., eom=int(eom))
    with patch.object(cc, 'bin_path', return_value=sys.executable), \
            patch.object(cc, 'subprocess', SimpleNamespace(run=lambda *a, **kw: proc)), \
            patch.object(wavfile, 'write', return_value=None):
        r = cc.content_check({'require-pass-reports': strict}, [], rec, claim, 0., 30.)
    require(cc.burst_result(False, r)[0] == cc.NO_DECODE, 'failed receiver promoted')
    require('verified_bytes' in r and r['verdict'] != 'not checked', ('invalid report', r.get('why')))
    return r['verdict'], r['verified_bytes'], cc.is_real(r), r.get('last_bits_verdict')


def compare(cc, rc, mode, received, claim, encode, eom):
    # Keep both re-encodes, equalization, soft evidence, windows and report decisions.
    args = SimpleNamespace(rx=None, tx=None, capture='test.wav', bytes=None, frames_json=None,
                           require_rx_success=False, offset_hz=0.)
    kv = dict(mode=mode, start_s='0.0', success='1', eom=str(int(eom)))
    buf = StringIO()
    bits, width = rc.block_layout(mode)
    require(bits == cc.block_bits(mode), 'block sizes')
    windows = []
    original = rc.print_window_check

    def record(i, start, length, *args):
        windows.append((i, start, length))
        return original(i, start, length, *args)

    def reference(tx, label, data, work):
        require(label == mode and len(claim) == len(data), 'reference')
        return k.j.h.sample(rc, encode(data), False)

    def fixed(bb, d, u, group, n):
        return np.zeros(min(n, rc.frames_held(bb, d, u+group)), dtype=int)

    with patch.multiple(rc, decode=lambda *a, **kw: (None, None), messages=lambda x: [(kv, claim)],
                        tx_symbols=reference, baseband=lambda *a: received,
                        find_data_start=lambda *a: (1., 0), probe_level=lambda *a: 1.,
                        carries_probes=lambda *a: False, track=fixed, print_window_check=record), redirect_stdout(buf):
        rc.check(args, None, 8000, None)
    blocks = cc.eom_blocks(mode, len(claim)) if eom else 8*len(claim)//bits
    require(windows == [(i, width*i, width) for i in range(blocks)], 'physical partition')
    decisions = [parse(cc, buf.getvalue(), claim, mode, eom, strict) for strict in (False, True)]
    require(decisions[0] == decisions[1], 'strict disagreement')
    require(eom == (decisions[0][-1] is None), 'last bits coverage')
    return decisions[0]


def marked(cc, rc, exe, mode, multiple):
    _, _, first, clean, payload, wrong, encode = k.inputs(cc, exe, mode, multiple)
    for restored in (False, True):
        z = k.j.e.isolate(rc, clean, first, (2,) if restored else ())
        received = k.j.h.sample(rc, z, False)
        for err, claim in enumerate((payload, wrong)):
            result = compare(cc, rc, mode, received, claim, encode, True)
            yield (mode, multiple, restored, err), result, payload, claim


def check_row(result, payload, claim):
    verdict, credit, real, _ = result
    require(0 <= credit <= len(claim) and claim[:credit] == payload[:credit], 'unsupported credit')
    require(not real or (payload == claim and credit == len(claim)), 'false real')
    require(payload != claim or real, 'exact loss')


if __name__ == '__main__':
    cc, rc = load(Path(sys.argv[1]))
    exe = str(Path(sys.argv[2]).resolve())
    for mode in k.MODES:
        for multiple in (5, 6):
            for key, r, truth, claim in marked(cc, rc, exe, mode, multiple):
                print(key, r, flush=True)
                check_row(r, truth, claim)
