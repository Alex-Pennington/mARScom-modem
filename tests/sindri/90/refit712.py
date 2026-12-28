"""Offline first-block reslicing. Intact symbols enter paired scoring only."""
import json
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
from shift656 import PIN


def points(repo):
    table = subprocess.check_output(['git', '-C', repo, 'show',
        PIN+':third_party/m110b-appc/src/tables.cpp'], text=True)
    part = table.split(' q64 = []')[1].split('std::vector<cf> v')[0]
    q = np.array(re.findall(r'\{(-?[\d.]+)f,\s*(-?[\d.]+)f\}', part), dtype=np.float32)
    assert q.shape == (64, 2)
    return q[:, 0].astype(float)+1j*q[:, 1]


def nearest(q, z):
    return np.argmin(abs(z[:, None]-q), axis=1)


def fit(q, samples):
    u, v, p, r, sep = np.array(samples).T
    point = p+1j*r
    y = point+u+1j*v
    native = nearest(q, y)
    assert np.max(abs(point-q[native])) < 1e-9
    assert np.allclose(np.partition(abs(point[:, None]-q)**2, 1)[:, 1], sep)
    # Estimate from eight neighbors either side, omitting the center.
    w = np.ones(17)
    w[8] = 0
    g = np.convolve(y*point.conj(), w, 'same')/np.convolve(abs(point)**2, w, 'same')
    assert g.real.min() > .5
    return [native, nearest(q, y/g.real), nearest(q, y/g)]


def run(repo, path):
    q = points(repo)
    total = np.zeros((2, 6), dtype=int)
    for line in path.read_text().splitlines():
        item = json.loads(line)
        e = item['whole']
        assert e == item['stream'] and e['ok'] and e['clean'] and e['eom']
        native, *fits = fit(q, e['samples'])
        if item['label'] == 'full':
            assert e['exact']
            reference = native
            seed = item['seed']
        assert seed == item['seed']
        size = min(e['bits']//6, 256)
        assert np.flatnonzero(native[:size] != reference[:size]).tolist() == e['bad_symbols']
        # XOR scrambling cancels in paired label differences.
        def errors(values):
            return sum(int(t).bit_count() for t in values[:size]^reference[:size])
        before = errors(native)
        assert before == e['errors']
        print(seed, item['label'], before, *[errors(v) for v in fits])
        for counts, v in zip(total, fits):
            after = errors(v)
            counts += [before, after, before > 0 and after == 0, before == 0 and after > 0,
                       np.count_nonzero((native[:size] == reference[:size]) &
                                        (v[:size] != reference[:size])),
                       np.count_nonzero(native[size:] != v[size:])]
    print(total.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
