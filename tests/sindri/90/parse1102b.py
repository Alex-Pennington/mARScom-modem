# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-check the controlled inputs through the pinned checker and report parser."""
import sys
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from scope1102b import geometry, require


def replay(cc, rc, mode, claim, frames, kind, success=True):
    """Supply idealized frame counts to check(), preserving its loop and tail geometry."""
    n, width, tail, available = geometry(cc, mode, len(claim), kind)
    require(kind in ('absent', 'drift', 'marked', 'weak'), 'synthetic geometry only')
    kv = dict(mode=mode, start_s='0.0', success=str(int(success)), eom=str(int(bool(tail))))
    # Only lengths are read from these ranges. No samples, channel or decoder.
    span = range((available+1)*40*rc.SPS)
    control = range(len(span))
    args = SimpleNamespace(rx=None, tx=None, capture='case.wav', bytes=None, frames_json=None,
                           require_rx_success=False, offset_hz=0.)
    counts = np.bincount(frames, minlength=available)
    widths = []
    printer = rc.print_window_check

    def record(i, start, length, *a):
        widths.append((i, start, length))
        printer(i, start, length, *a)

    def agree(bb, d, tb, t0, rate, nf, off, soft=False, fpb=None):
        require(nf <= available and d == t0 == 0, 'unexpected frame access')
        weak = (np.arange(nf) >= 2*width) & (kind == 'weak')
        p = np.where(weak, 15, 20)
        data = p-counts[:nf] if tb is span else np.full(nf, 10)
        if not soft:
            return p, data
        dd = np.repeat(np.where(weak, 0, counts[:nf])[:, None], len(rc.TAUS), axis=1)
        return p, data, np.zeros_like(dd), dd, np.where(weak, 1., 100.)

    buf = StringIO()
    with patch.multiple(rc, decode=lambda *a, **kw: (None, None), messages=lambda x: [(kv, claim)],
                        tx_symbols=lambda tx, m, pl, work: span if pl == claim else control,
                        baseband=lambda *a: span, find_data_start=lambda *a: (1., 0),
                        probe_level=lambda *a: 1., carries_probes=lambda *a: False,
                        track=lambda *a: np.zeros(a[-1]), frame_agreement=agree,
                        print_window_check=record), redirect_stdout(buf):
        rc.check(args, None, 8000, None)
    require(widths == [(j, j*width, width) for j in range(n)], 'production block layout differs')
    proc = SimpleNamespace(returncode=0, stdout=buf.getvalue())
    rec = dict(mode=mode, start_s=0., eom=int(bool(tail)))
    for strict in (False, True):
        # Stub only the program boundary. Use the actual text parser and its checks.
        with patch.object(cc, 'bin_path', return_value=sys.executable), \
             patch.object(cc, 'subprocess', SimpleNamespace(run=lambda *a, **kw: proc)), \
             patch.object(wavfile, 'write', return_value=None):
            c = cc.content_check({'require-pass-reports': strict}, [], rec, bytes(claim), 0., 30.)
        yield cc.burst_result(success, c)[0], c.get('verified_bytes'), cc.is_real(c)
