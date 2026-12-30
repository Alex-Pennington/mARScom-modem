# SPDX-License-Identifier: GPL-3.0-or-later
"""Score adjacent intervals using path gains learned only from their neighbor."""
import subprocess

from blend604ch import Path, sys, np, TemporaryDirectory, chdir, explained, case, replay, pack
from pooling604cf import instrument, kit, build
from screen604ab import args


def parts(x):
    return (x[..., 0:1], x[..., 1:2], x[..., 2:3]+1j*x[..., 3:4],
            x[..., 4::4]+1j*x[..., 5::4], x[..., 6::4]+1j*x[..., 7::4])


def prediction(train, test):
    aa, bb, ab, ay, by = parts(train)
    det = aa*bb-abs(ab)**2
    assert np.all(det > 0)
    u = (bb*ay-ab*by)/det
    v = (aa*by-ab.conj()*ay)/det
    aa, bb, ab, ay, by = parts(test)
    return (2*(u.conj()*ay+v.conj()*by-u.conj()*ab*v).real
            - aa*abs(u)**2 - bb*abs(v)**2)


def scores(x, e):
    forward = prediction(x[:, :-1], x[:, 1:]).sum(1)/e[1:].sum(0)
    reverse = prediction(x[:, 1:], x[:, :-1]).sum(1)/e[:-1].sum(0)
    return {'forward': forward, 'reverse': reverse, 'mean': (forward+reverse)/2}


def measure(ids, x, e, truth, inserted=False):
    assert len(set(ids)) == len(x)
    t = ids.index(truth)
    if inserted:
        assert t == len(ids)-1
    for name, offsets in scores(x, e).items():
        q = offsets.max(1)
        pool = q[:-1] if inserted else q
        i = int(pool.argmax())
        assert (abs(pool-pool[i]) < 1e-12).sum() == 1
        print(name, 'winner errors', (ids[i]^truth).bit_count(), 'offset', offsets[i].argmax()-1,
              'truth rank', 1+(q > q[t]).sum(), 'margin', round(float(q[t]-np.delete(q, t).max()), 9))


def control(d):
    row = case(29126417)
    argv = args(row)
    argv[10] = 'truth'
    t = subprocess.check_output([d/'baseline', *argv, d/'unused'], text=True).strip()
    assert len(t) == 52 and t.isalnum()
    truth = pack(t, 0)

    def observe(f):
        instrument(f)
        # One extra diagnostic score only after the real winner has been chosen.
        k = '    std::fprintf(stderr,"Ranked %d %ld %llu %llu",int(flat604),block,'
        kit.replace(f, k, f'    (void)score({truth}ULL);\n'+k)

    exe = d/'predict604ci'
    build(exe, observe)
    with TemporaryDirectory() as tmp, chdir(tmp):
        obs, log = replay(d, exe, row)
        stats = np.fromfile('moments.bin', dtype=np.float64).reshape(-1, 26, 16)
    assert obs[1] == t and obs[2][0] == obs[2][1]
    assert obs[2][0][2:4] == (1, 208) and obs[2][0][-1][10:] == t[10:]
    rows = [s.split() for s in log if s.startswith('Align604 ')]
    assert len(rows) == len(stats)
    for a in ('0', '1'):
        p = next(s.split()[2] for s in log if s.startswith(f'Trace {a} '))
        e, = [s.split() for s in log if s.startswith(f'Energy604 {a} {p} ')]
        energy = np.array(list(map(float.fromhex, e[6:]))).reshape(26, 3)
        ix = [i for i, line in enumerate(rows) if line[1:3] == [a, p]]
        words = [int(rows[i][3]) for i in ix]
        assert len(ix) == 1537+8*820+1 and words[-1] == truth and truth not in words[:-1]
        values = explained(stats[ix]).sum(1)/energy.sum(0)
        np.testing.assert_allclose(values, [list(map(float.fromhex, rows[i][4:])) for i in ix],
                                   atol=1e-12, rtol=0)
        winner = words[int(values[:-1].max(1).argmax())]
        assert winner == pack(obs[2][int(a)][-1], 0) and (winner^truth).bit_count() == 21
        ids, idx = np.unique(words[:-1], return_index=True)
        print('29126417', a, len(ids), 'native inserted rank',
              1+(values[idx].max(1) > values[-1].max()).sum())
        x = stats[ix][np.r_[idx, len(ix)-1]]
        measure(ids.tolist()+[truth], x, energy, truth, True)
        np.savez(d/f'predict604ci-{a}.npz', ids=ids, stats=x, energy=energy, truth=truth)


def report(d):
    for a in (0, 1):
        for j in (3, 4, 8):
            with np.load(d/f'pooling604cf-{a}-{j}.npz') as data:
                print('30126424', a, j)
                measure(data['ids'].tolist(), data['stats'], data['energy'], int(data['target']))
    control(d)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
