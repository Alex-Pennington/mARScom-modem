# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise adjacent-partition averaging in a scratch build with dynamic parents."""
from collections import defaultdict

from alignment604cd import instrument, kit, build, rank, replay, SEEDS, cases, pack, Path, sys, np
from pooling604cf import explained


def patch(f, trace=False):
    if trace:
        instrument(f)
    key = '        for (int start = 0; start < count; start += step) {'
    kit.replace(f, key, '''
        double last_aa=0, last_bb=0;
        cplx last_ab{};
        std::vector<cplx> last_ay(alignments), last_by(alignments);
''' + key)
    key = '''            const double det = aa * bb - std::norm(ab);
            if (det <= 0) continue;
            for (int j = 0; j < alignments; ++j)
                explained[j] += (bb * std::norm(ay[j]) + aa * std::norm(by[j]) -
                                 2 * std::real(std::conj(ay[j]) * ab * by[j])) / det;'''
    kit.replace(f, key, '''
            // Union of even and odd pairings with singleton endpoints.
            auto add = [&](int j, double a2, double b2, cplx cross, cplx u, cplx v) {
                const double det=a2*b2-std::norm(cross);
                if(det>0)
                    explained[j]+=0.5*(b2*std::norm(u)+a2*std::norm(v)
                        -2*std::real(std::conj(u)*cross*v))/det;
            };
            for(int j=0;j<alignments;++j) {
                if(start==0) add(j,aa,bb,ab,ay[j],by[j]);
                if(start+step==count) add(j,aa,bb,ab,ay[j],by[j]);
                if(start>0)
                    add(j,aa+last_aa,bb+last_bb,ab+last_ab,ay[j]+last_ay[j],by[j]+last_by[j]);
            }
            last_aa=aa; last_bb=bb; last_ab=ab;
            last_ay=ay; last_by=by;''')


def verify(d, obs, log):
    _, truth, arms = obs
    traces, pools, groups = defaultdict(list), {}, defaultdict(list)
    for line in log:
        x = line.split()
        if not x or x[0] not in ('Trace', 'Ranked', 'Align604'):
            continue
        a, p = key = tuple(map(int, x[1:3]))
        if x[0] == 'Trace':
            traces[a].append(p)
        elif x[0] == 'Ranked':
            pools[key] = list(map(int, x[5:]))
        else:
            groups[key].append((int(x[3]), tuple(map(float.fromhex, x[4:]))))
    seen = set()
    for key, rows in groups.items():
        a, p = key
        j = traces[a].index(p)
        target, emitted = pack(truth, j), pack(arms[a][-1], j)
        old = rank(rows, pools[key], target, emitted)
        with np.load(d/f'pooling604cf-{a}-{j}.npz') as frozen:
            m, e = frozen['stats'], frozen['energy']
            # One singleton at each end plus all 25 overlapping pairs.
            q = (explained(m[:, [0, -1]]).sum(1)+explained(m[:, :-1]+m[:, 1:]).sum(1))/(2*e.sum(0))
            scores = dict(rows)
            ids = frozen['ids'].tolist()
            shared = [i for i, w in enumerate(ids) if w in scores]
            assert len(shared) >= old[0] and target in ids
            np.testing.assert_allclose(q[shared], [scores[ids[i]] for i in shared], atol=1e-12, rtol=0)
            print('arm', a, 'block', j, 'shared', len(shared), 'counts/rank/errors', old[:5],
                  'new winner outside original', emitted not in ids, 'deficit', old[-1], flush=True)
            seen.add((a, j))
    assert seen == {(a, j) for a in (0, 1) for j in (3, 4, 8)}


def case(seed, snr=-3, mode='dual'):
    row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
    row[0], row[1], row[7] = seed, snr, mode
    return row


def exact(truth, r):
    return bool(r[0] and r[1] and r[2] and r[3] == 4*len(truth) and r[-1] == truth)


def discovery(d):
    exe = d/'dynamic604cg'
    build(exe, lambda f: patch(f, True))
    row = case(30126424)
    base, _ = replay(d, d/'baseline', row)
    obs, log = replay(d, exe, row)
    assert base[:2] == obs[:2]
    assert all(r[2] and r[3] == 464 and (int(r[-1], 16)^int(base[1], 16)).bit_count() == 16
               for r in base[2])
    verify(d, obs, log)
    return all(exact(obs[1], r) for r in obs[2])


def grade(t, r, noise):
    from region604bz import prefix
    n, err = prefix(t, r[-1])
    if noise:
        return ('false' if r[2] else 'none', n, 0)
    kind = 'exact' if exact(t, r) else 'wrong' if r[2] else 'missing'
    return kind, n, err+max(0, 4*(len(r[-1])-len(t)))


def decision(before, after):
    b, n, e = before
    a, k, f = after
    if ((a == 'false' and b != 'false') or (b == 'exact' and a != 'exact')
            or (a == 'wrong' and b != 'wrong') or f > e or (n > k and not e)):
        return 'reject'
    return 'gain' if a == 'exact' and b != 'exact' else 'other'


def screen(d):
    exe = d/'paired604cg'
    build(exe, patch)
    gains, failures = set(), set()
    rows = [case(i) for i in (30126421, 29126417, *range(31126431, 31126435))]
    rows.extend([case(31126431, 8), case(31126435, -3, 'null')])
    for row in rows:
        before, _ = replay(d, d/'baseline', row)
        after, _ = replay(d, exe, row)
        assert before[:2] == after[:2]
        key = row[0], row[1], row[7]
        t = before[1]
        for arm, (b, a) in enumerate(zip(before[2], after[2])):
            prior, new = [grade(t, r, row[7]=='null') for r in (b, a)]
            result = decision(prior, new)
            print(key, len(t)*4, arm, prior, new, result, flush=True)
            if result == 'gain' and row[0] >= 31126431:
                gains.add(key)
            if result == 'reject':
                failures.add(key)
    print('fresh gains', sorted(gains), 'failures', sorted(failures))
    return bool(gains) and not failures


def first_block(record, log, arm):
    from alignment604cd import expand
    _, truth, results = record
    p = next(row.split()[2] for row in log if row.startswith(f'Trace {arm} '))
    scores = [row.split()[3:] for row in log if row.startswith(f'Align604 {arm} {p} ')]
    pool, = [list(map(int, row.split()[5:])) for row in log if row.startswith(f'Ranked {arm} {p} ')]
    visits = [int(row[0]) for row in scores]
    values = {int(w): max(map(float.fromhex, s)) for w, *s in scores}
    assert len(pool) == 1537 and visits[1537:] == list(expand(pool[:8]))
    order = lambda w: (values[w], w)
    assert sorted(visits[:1537], key=order, reverse=True) == pool
    best = max(values, key=order)
    assert best == pack(results[arm][-1], 0)
    ref = pack(truth, 0)
    assert results[arm][2:4] == (1, 208) and truth[10:] == results[arm][-1][10:]
    print('arm', arm, 'nearest initial/parent/visited, winner errors',
          [min((w^ref).bit_count() for w in group) for group in (pool, pool[:8], values, [best])],
          'winner initial', best in pool, flush=True)
    return pool, best, values


def displacement(d):
    native = d/'native604cg'
    build(native, instrument)
    row = case(29126417)
    old, log = replay(d, native, row)
    new, trace = replay(d, d/'dynamic604cg', row)
    assert old[:2] == new[:2]
    for arm in (0, 1):
        p, x, a = first_block(old, log, arm)
        q, y, b = first_block(new, trace, arm)
        assert sorted(p) == sorted(q)
        ref = pack(old[1], 0)
        assert ((x^ref).bit_count(), (y^ref).bit_count()) == (21, 26)
        print('shared parents', len(set(p[:8]) & set(q[:8])), 'shared visits', len(a.keys() & b.keys()),
              'old reached new', y in a, 'new reached old', x in b,
              'repaired', ((x^ref) & (x^y)).bit_count(), 'introduced', ((y^ref) & (x^y)).bit_count())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[1]).resolve()
    if discovery(d):
        print('screen passed', screen(d))
        displacement(d)
    else:
        print('failed discovery')
