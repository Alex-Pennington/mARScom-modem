# SPDX-License-Identifier: GPL-3.0-or-later
"""Identify the first damaged word on the single fresh 603g wrong delivery."""
from pathlib import Path
from tempfile import TemporaryDirectory

import ramp603b as ramp


def trace(build):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        bits, base, noise, start = ramp.fixture(build, work, 29120107)
        wave = work/'wave'
        y = ramp.fourier(base, ramp.delay(len(base), start, -1))[0]
        row, _, _, _ = ramp.receive(build, wave, y+noise, bits)
        assert row['verdict'] == 'W' and row['fields'][:4] == [1, 1, 1, 240]
        assert sum(e[2] for e in row['errors']) == 28
        for key in ('errors', 'recovery', 'changed', 'target'):
            print(key, row[key])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        build = Path(tmp)
        ramp.build(Path(__file__).resolve().parents[2], build)
        trace(build)
