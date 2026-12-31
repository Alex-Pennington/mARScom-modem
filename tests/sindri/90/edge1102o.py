# SPDX-License-Identifier: GPL-3.0-or-later
"""R34. Unchanged stock and block-local soft references, fixed timing."""
from functools import lru_cache
import hashlib
import inspect
import json
from pathlib import Path
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

from visible1102n import MODE, compare, k, load, positions, require, symbols

FIRST = 11025000
DB = [5]*4 + [6]*2 + [None]


def local(rc):
    # load() checks the unmodified file's Git blob and module path before use.
    s = inspect.getsource(rc.frame_agreement)
    for a, b in [
        ('gsum = zp.sum(1) + np.append(zp[0].sum(), zp[:-1].sum(1))',
         'prev_index = np.arange(nf) - (np.arange(nf) % fpb != 0)\n'
         '    gsum = zp.sum(1) + zp[prev_index].sum(1)'),
        ('np.vstack([rp[:1], rp[:-1]])', 'rp[prev_index]'),
        ('np.vstack([refp[:1], refp[:-1]])', 'refp[prev_index]')]:
        require(s.count(a) == 1, 'soft estimate anchor')
        s = s.replace(a, b)
    scope = dict(vars(rc))
    exec(compile(s, '<block-local>', 'exec'), scope)
    return scope['frame_agreement']


def measure(cc, rc, exe, j):
    seed, db = FIRST+j, DB[j]
    a, b = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(180)
    clean = symbols(exe, MODE, truth, False)
    audio = k.j.h.sample(rc, clean, False)
    if db is not None:
        z = b.standard_normal(len(audio)) + 1j*b.standard_normal(len(audio))
        audio += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    audio.flags.writeable = False
    sha = hashlib.sha256(audio.tobytes()).hexdigest()
    idx = positions(rc)[24]
    require(sum(x < 40 for x in idx) == 2 and sum(x < 1360 for x in idx) == 8, 'support')

    @lru_cache(12)
    def encode(data):
        return symbols(exe, MODE, data)

    ref = encode(truth)
    require(np.array_equal(ref[:5760], clean[:5760]), 'reference')
    functions = [rc.frame_agreement, local(rc)]
    for block in range(-1, 4):
        claim = bytearray(truth)
        if block >= 0:
            claim[45*block+3] ^= 1
        claim = bytes(claim)
        altered = np.flatnonzero(abs(ref-encode(claim)) > .1)
        wanted = tuple(block*1440+i for i in idx) if block >= 0 else ()
        require(tuple(altered) == wanted, 'changed positions')
        obs, scores = {}, {}
        for arm in ((0, 1) if (block+j) % 2 else (1, 0)):
            def record(*args, **kwargs):
                res = functions[arm](*args, **kwargs)
                if len(res) == 2:
                    return res  # hard-only synchronization pass
                require(arm not in obs and len(res) == 5, 'observation')
                obs[arm] = res
                return res
            start = process_time_ns()
            with patch.object(rc, 'frame_agreement', record):
                verdict, credit, real, _ = compare(cc, rc, MODE, audio, claim, encode, False)
            scores[arm] = [verdict, credit, real, process_time_ns()-start]
        edge = np.array([36, 72, 108])
        ordinary = np.delete(np.arange(len(obs[0][-1])), edge)
        for i, (x, y) in enumerate(zip(obs[0], obs[1], strict=True)):
            require(np.array_equal(x[ordinary], y[ordinary]) and (i >= 2 or np.array_equal(x, y)),
                    'outside edge or hard decision changed')
        sep = [obs[arm][-1][edge].tolist() for arm in (0, 1)]
        yield [seed, sha, block, sep, scores[0], scores[1]]


def score(rows):
    keys = [(FIRST+j, block) for j in range(len(DB)) for block in range(-1, 4)]
    waves, evidence = {}, {}
    for (seed, sha, block, sep, stock, trial), key in zip(rows, keys, strict=True):
        require((seed, block) == key and len(bytes.fromhex(sha)) == 32 and
                waves.setdefault(seed, sha) == sha, 'case')
        require(np.shape(sep) == (2, 3) and np.all(np.isfinite(sep)) and np.min(sep) > 0, 'sep')
        require(evidence.setdefault(seed, sep) == sep, 'claim-dependent separation')
        for label, n, real, t in (stock, trial):
            require(type(real) is bool and type(n) is int and 0 <= n <= 180 and
                    type(t) is int and t > 0 and (label == 'content ok') == real == (n == 180) and
                    label in ('content wrong', 'content ok', 'content not verifiable') and
                    (label != 'content wrong' or n == 0), 'outcome')
    require(len(set(waves.values())) == len(DB), 'signal reuse')
    for db in (5, 6, None):
        seeds = [s for s in waves if DB[s-FIRST] == db]
        pairs = [r for r in rows if r[0] in seeds]
        print(db, 'edge medians', np.median([evidence[s] for s in seeds], axis=(0, 2)))
        for arm in (4, 5):
            for kind in (-1, 0, 1):
                group = [r for r in pairs if min(1, r[2]) == kind]
                print(db, arm, kind, len(group), sum(r[arm][2] for r in group),
                      sum(r[arm][0] == 'content not verifiable' for r in group),
                      sum(r[2] >= 0 and r[arm][1] > 45*r[2]+3 for r in group))
    print('changes', [(r[0], r[2], r[4][:3], r[5][:3]) for r in rows if r[4][:3] != r[5][:3]])
    print('CPU seconds', [sum(r[a][3] for r in rows)/1e9 for a in (4, 5)])


if __name__ == '__main__':
    if sys.argv[1] == 'score':
        score([json.loads(x) for x in Path(sys.argv[2]).read_text().splitlines()])
    else:
        cc, rc = load(Path(sys.argv[1]))
        for j in range(len(DB)):
            for row in measure(cc, rc, str(Path(sys.argv[2]).resolve()), j):
                print(json.dumps(row), flush=True)
