# SPDX-License-Identifier: GPL-3.0-or-later
"""Follow paired sample changes through the pinned playback checker and parser."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import edge1102i as e
from scope1102b import require

h = e.h
LENGTHS = (25, 26, 32, 33)


def locations(lines, wrong, restored):
    """Counted positions relative to the first frame of the final physical block."""
    require(lines in LENGTHS, 'unexpected length')
    n = 35*lines-2-36*(lines-1)
    hard = tuple(i for i in e.SUPPORT[0] if wrong and i < n)
    return hard, tuple(i for i in hard if i or restored)


def parse(cc, output, claim, strict, mode, eom):
    proc = SimpleNamespace(returncode=0, stdout=output)
    rec = dict(mode=mode, start_s=0., eom=eom)
    with patch.object(cc, 'bin_path', return_value=sys.executable), \
            patch.object(cc, 'subprocess', SimpleNamespace(run=lambda *a, **kw: proc)), \
            patch.object(wavfile, 'write', return_value=None):
        result = cc.content_check({'require-pass-reports': strict}, [], rec, claim, 0., 30.)
    require(cc.burst_result(False, result)[0] == cc.NO_DECODE, 'failure promoted')
    if eom:
        require(result.get('tail') == 'covered by the blocks', 'missing marked report')
    return cc.burst_result(True, result)[0], result.get('verified_bytes'), cc.is_real(result)


def compare(cc, rc, probe, received, claim, lines, expected):
    """Supply the message and timing. Keep the checker loop, observations and printout."""
    return playback(cc, rc, received, claim, lines, expected, '600S', 0, 35*lines,
                    36*(lines-1), lambda payload: h.encode(probe, payload))


def playback(cc, rc, received, claim, lines, expected, mode, eom, n, first, encode):
    require(n//lines == 35 and len(claim)//cc.block_bytes(mode) == lines, 'bad layout')
    kv = dict(mode=mode, start_s='0.0', success='1', eom=str(eom))
    args = SimpleNamespace(rx=None, tx=None, capture='case.wav', bytes=None, frames_json=None,
                           require_rx_success=False, offset_hz=0.)
    buf, widths, traces = StringIO(), [], []
    original = rc.print_window_check

    def record(i, start, length, pok, dok, dp, dd, u, k, sep, rate):
        widths.append((i, start, length))
        require(len(pok) == n and u == k == 20 and rate == mode[:-1], 'wrong dimensions')
        sl = slice(start, start+length-rc.TAIL)
        col = rc.TAUS.index(rc.TAU)
        require(not dp[sl, col].any(), 'unexpected far probe')
        if i == lines-1:
            idx = np.arange(start, start+length-rc.TAIL)-first
            hard = tuple(np.repeat(idx, u-dok[sl]))
            far = tuple(np.repeat(idx, dd[sl, col]))
            traces.append((hard, far))
        else:
            require(not dd[sl, col].any() and np.all(dok[sl] == u), 'earlier window changed')
        original(i, start, length, pok, dok, dp, dd, u, k, sep, rate)

    def reference(tx, label, payload, work):
        require(label == mode and len(payload) == len(claim), 'wrong reference')
        return h.sample(rc, encode(payload), False)

    with patch.multiple(rc, decode=lambda *a, **kw: (None, None), messages=lambda x: [(kv, claim)],
                        tx_symbols=reference, baseband=lambda *a: received,
                        find_data_start=lambda *a: (1., 0), probe_level=lambda *a: 1.,
                        carries_probes=lambda *a: False, track=lambda *a: np.zeros(a[-1], dtype=int),
                        print_window_check=record), redirect_stdout(buf):
        rc.check(args, None, 8000, None)
    require(widths == [(i, 35*i, 35) for i in range(lines)], 'different printed partition')
    require(traces == [expected], ('wrong locations', traces, expected))
    decision = [parse(cc, buf.getvalue(), claim, strict, mode, eom) for strict in (False, True)]
    passed = len(expected[1]) < 2
    want = (cc.REAL, len(claim), True) if passed else (cc.CONTENT_WRONG, 0, False)
    require(decision == [want, want], ('unexpected credit', decision))
    return passed


def trial(cc, rc, probe, lines):
    require(rc.TAIL == 2 and rc.TAU == 15 and rc.SPS == 20, 'different checker')
    payload = np.random.default_rng(11021000+lines).bytes(45*lines)
    altered = bytearray(payload)
    altered[-45] ^= 1
    clean = h.encode(probe, payload)
    for restored in (False, True):
        z = e.isolate(rc, clean, (lines-1)*36, (2,) if restored else ())
        received = h.sample(rc, z, False)[:(35*lines+1)*40*rc.SPS]
        for wrong, claim in enumerate((payload, bytes(altered))):
            expected = locations(lines, wrong, restored)
            credit = compare(cc, rc, probe, received, claim, lines, expected)
            yield (lines, restored, wrong), credit


def verify(records):
    want = {(n, r, w) for n in LENGTHS for r in (False, True) for w in (0, 1)}
    totals = [0, 0, 0]
    for key, credit in records:
        require(key in want, 'unexpected or duplicate')
        want.remove(key)
        n, r, w = key
        require(credit == (not w or n == 33 or (n in (26, 32) and not r)), 'unexpected credit')
        totals[(1+int(r)) if w else 0] += int(credit)
    require(not want, 'incomplete pairs')
    return totals


if __name__ == '__main__':
    check, checker = h.load(Path(sys.argv[1]))
    probe_path = str(Path(sys.argv[2]).resolve())
    print(verify(row for n in LENGTHS for row in trial(check, checker, probe_path, n)))
