# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank transmitted closed paths in their native state, using offline labels."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from list514 import outputs
from rank603e import pack, ramp


def instrument(out):
    src = out/'source'
    once = ramp.timing.b.once
    header = src/'m110d/appd_walsh.h'
    marker = '    walsh_visit_paths(s1, s2, code, [&](const auto& bits) {'
    header.write_text(ramp.timing.b.once(header.read_text(), marker, r'''
    for (int i=0; i<40; ++i)
        std::fprintf(stderr,"M603 %.17g %.17g\n", s1[i], s2[i]);
''' + marker + r'''
        std::fprintf(stderr,"P603 %010llx\n",(unsigned long long)pack(bits));'''))
    # An extra visitor scores width 32 without adding anything to native ranked.
    source = header.read_text()
    start = source.index('template<class Visit>\ninline void walsh_visit_paths')
    stop = source.index('inline std::vector<int> walsh_recover', start)
    wide = once(source[start:stop], 'width = 24', 'width = 32')
    wide = once(wide, 'walsh_visit_paths', 'observe32')
    source = source[:start]+wide+source[start:]
    mark = '    auto best = ranked.front();'
    header.write_text(once(source, mark, mark+r'''
    observe32(s1, s2, code, [&](const auto& v) {
        const auto word = pack(v);
        std::fprintf(stderr,"W603 %010llx %.17g\n",(unsigned long long)word,score(word));
    });'''))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                    '-DM110D_WALSH_FING_THR=2.0', '-I'+str(src), src/'probe.cpp',
                    '-o', out/'state'], check=True)


def measure(out, seed, j):
    with TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        bits, base, noise, start = ramp.fixture(out, work, seed)
        wave = work/'wave'
        (ramp.fourier(base, ramp.delay(len(base), start, 1))[0]+noise).tofile(wave)
        tr = ramp.invoke(out/'state', wave, SINDRI_REC603='1')
        assert tr.stdout == ramp.invoke(out/'plain', wave).stdout
        got = ramp.timing.b.parse_result(tr.stdout)
        assert got[:5] == [1, 1, 1, 240, 7]
        data = np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]), dtype=np.uint8))
        assert (data != bits).sum() == (17 if seed == 29120105 else 0)
        rows = [s.split() for s in tr.stderr.splitlines()]
        assert [int(t[1]) for t in rows if t and t[0] == 'Q603'] == [j]
        soft = np.array([t[1:] for t in rows if t and t[0] == 'M603'], dtype=float)
        paths = np.array([int(t[1], 16) for t in rows if t and t[0] == 'P603'])
        assert soft.shape == (40, 2) and len(paths) == len(np.unique(paths)) == 1536
        wide = [(int(t[1], 16), float(t[2])) for t in rows if t and t[0] == 'W603']
        assert len(wide) == len(dict(wide)) == 2048
        assert [w for i, (w, _) in enumerate(wide) if i%32 < 24] == paths.tolist()
        return soft, paths, pack(bits[40*j:40*j+40]), wide


def metric_table(soft):
    # Low bit in a seven-bit window is oldest. outputs expects newest low.
    reverse = np.array([int(f'{i:07b}'[::-1], 2) for i in range(128)])
    a, b = outputs(reverse)
    return soft @ np.stack([1-2*a, 1-2*b])


def score(table, packed):
    return sum(row[(packed >> i) & 127] for i, row in enumerate(table))


def state_rank(table, ref, threshold, eps):
    # End state fixes the last six input bits. Split at the halfway
    # state. Each side has 14 unconstrained bits per intermediate state.
    n = len(table)//2
    assert n >= 6 and len(table) == 2*n
    last = ref >> (2*n-6)
    choices = np.arange(1 << n, dtype=np.int64)
    left = score(table[:n], (choices << 6) | last).reshape(64, -1)
    right = score(table[n:], choices | (last << n)).reshape(-1, 64).T
    right.sort(axis=1)
    strict = inclusive = 0
    for a, b in zip(left, right, strict=True):
        strict += len(a)*len(b)-int(np.searchsorted(b, threshold+eps-a, side='right').sum())
        inclusive += len(a)*len(b)-int(np.searchsorted(b, threshold-eps-a).sum())
    return strict, inclusive, (left.max(axis=1)+right[:, -1]).max()


def check():
    # Enumerate 2^10 alternatives for a short code, including the all-tie case.
    for soft in (np.zeros((16, 2)), np.random.default_rng(60306).integers(-4, 5, (16, 2))):
        table = metric_table(soft)
        ref = 0xBC74
        choices = (ref & ~1023) | np.arange(1024)
        scores = score(table, (choices << 6) | (ref >> 10))
        target = scores[ref & 1023]
        assert state_rank(table, ref, target, 0) == (
            (scores > target).sum(), (scores >= target).sum(), scores.max())


def audit(soft, paths, ref, wide):
    check()
    ref = int(ref)
    table = metric_table(soft)
    vals = score(table, (paths << 6) | (paths >> 34))
    target = score(table, (ref << 6) | (ref >> 34))
    groups = (paths >> 34).reshape(64, 24)
    assert len(set(groups[:, 0])) == 64 and (groups == groups[:, :1]).all()
    eps = 1e-11*abs(soft).sum()
    assert (np.diff(vals.reshape(64, 24), axis=1) <= eps).all()
    within = vals[(paths >> 34) == (ref >> 34)]
    strict, inclusive, best = state_rank(table, ref, target, eps)
    assert abs(best-within[0]) <= eps and inclusive == strict+1
    assert (ref in paths) == (inclusive <= 24)
    assert min(24, strict) == (within > target+eps).sum()
    match, = [i for i, (word, _) in enumerate(wide) if word == ref]
    assert match%32+1 == inclusive
    quality = dict(wide)[ref]
    native = max(v for i, (_, v) in enumerate(wide) if i%32 < 24)
    print('width 32 waveform rank', 1+sum(v > quality for _, v in wide),
          'truth / native top path / wide top path', quality, native, max(dict(wide).values()))
    print('rank', inclusive, 'gap within / global / cutoff, normalized by L1',
          (best-target)/abs(soft).sum(), (max(vals)-target)/abs(soft).sum(),
          (within[-1]-target)/abs(soft).sum())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        ramp.build(Path(__file__).resolve().parents[2], out)
        instrument(out)
        for seed, word in ((29120105, 1), (29120106, 2)):
            audit(*measure(out, seed, word))
