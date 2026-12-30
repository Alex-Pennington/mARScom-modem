# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit the native visited set by omitting one gain interval at a time."""
from collections import defaultdict
from contextlib import chdir
from tempfile import TemporaryDirectory

from alignment604cd import instrument, build, kit, pack, rank, np, Path, sys, cases, SEEDS, replay


def observer(f):
    instrument(f)
    channel = f.parents[1]/'channel/appe_channel.h'
    k = '            st.delay_samples.push_back((int)L);'
    kit.replace(channel, k, k + r'''
            std::fprintf(stderr,"Path604 %zu %d\n",pi,st.delay_samples.back());''')
    k = '    auto score = [&](uint64_t word) {'
    kit.replace(f, k, r'''
    static std::ofstream raw604("intervals.bin",std::ios::binary);
    std::fprintf(stderr,"Energy604 %d %ld %d %d %d",int(flat604),block,delay,step,count);
    for(int first604=0;first604<count;first604+=step)for(int j=0;j<alignments;j++){
        double sum604=0;
        for(int n=first604;n<first604+step;n++) sum604+=std::norm(received[j][n]);
        std::fprintf(stderr," %a",sum604);
    }
    std::fputc('\n',stderr);
    std::vector<double> parts604(count/step*alignments);
''' + k)
    k = '        std::fill(explained.begin(), explained.end(), 0.0);'
    kit.replace(f, k, k + '\n        std::fill(parts604.begin(),parts604.end(),0.);')
    k = '            const double det = aa * bb - std::norm(ab);'
    kit.replace(f, k, '            const auto prev604=explained;\n'+k)
    k = '        }\n        double best = 0;\n        for (int j = 0; j < alignments; ++j)'
    kit.replace(f, k, '''
            for(int j=0;j<alignments;j++)
                parts604[start/step*alignments+j]=explained[j]-prev604[j];
        }
        raw604.write(reinterpret_cast<const char*>(parts604.data()),parts604.size()*sizeof(double));
        double best = 0;
        for (int j = 0; j < alignments; ++j)''')


def audit(words, contributions, energy, target, emitted):
    assert np.all(energy > 0) and len(words) == len(set(words))
    scores = contributions.sum(1)
    den = energy.sum(0)
    i, v = words.index(target), words.index(emitted)
    for j in range(len(energy)):
        q = ((scores-contributions[:, j])/(den-energy[j])).max(1)
        k = int(q.argmax())
        assert (abs(q-q[k]) < 1e-12).sum() == 1
        yield 1+int((q > q[i]).sum()), (target ^ words[k]).bit_count(), q[v]-q[i], q[k]-q[i]


def capture(d, exe, row, *, moments=False):
    baseline, _ = replay(d, d/'baseline', row)
    with TemporaryDirectory() as tmp, chdir(tmp):
        observed, log = replay(d, exe, row)
        assert observed == baseline
        raw = np.fromfile('intervals.bin', dtype=np.float64)
        if moments:
            stats = np.fromfile('moments.bin', dtype=np.float64).reshape(-1, 16)
            assert stats.size*3 == raw.size*16
    paths = [tuple(map(int, line.split()[1:])) for line in log if line.startswith('Path604 ')]
    assert paths == [(0, 0), (1, 10)]
    print('generated paths', paths)
    _, truth, arms = observed
    trace, pool, groups = defaultdict(list), {}, defaultdict(list)
    arrays = {}
    offset = 0
    for line in log:
        x = line.split()
        if not x or x[0] not in ('Trace', 'Ranked', 'Energy604', 'Align604'):
            continue
        arm, p = key = tuple(map(int, x[1:3]))
        if x[0] == 'Trace':
            trace[arm].append(p)
        elif x[0] == 'Ranked':
            pool[key] = list(map(int, x[5:]))
        elif x[0] == 'Energy604':
            delay, step, count = map(int, x[3:6])
            e = np.array(list(map(float.fromhex, x[6:]))).reshape(-1, 3)
            assert step == 96 and len(e)*step == count
            arrays[key] = delay, e, offset
        else:
            groups[key].append((int(x[3]), tuple(map(float.fromhex, x[4:]))))
            offset += arrays[key][1].size
    assert offset == raw.size and groups.keys() == pool.keys() == arrays.keys()
    for key, rows in groups.items():
        arm, p = key
        j = trace[arm].index(p)
        target, emitted = pack(truth, j), pack(arms[arm][-1], j)
        old = rank(rows, pool[key], target, emitted)
        delay, e, first = arrays[key]
        mat = raw[first:first+len(rows)*e.size].reshape(len(rows), *e.shape)
        np.testing.assert_allclose(mat.sum(1)/e.sum(0), [s for w, s in rows], atol=1e-12, rtol=0)
        ids, idx, inv = np.unique([w for w, s in rows], return_index=True, return_inverse=True)
        np.testing.assert_array_equal(mat[idx][inv.ravel()], mat)
        result = arm, j, delay, old, ids, mat[idx], e, target, emitted
        if moments:
            start = first//3
            block = stats[start:start+len(rows)*len(e)].reshape(len(rows), len(e), 16)
            np.testing.assert_array_equal(block[idx][inv.ravel()], block)
            result += (block[idx],)
        yield result


def report(d):
    exe = d/'interval604ce'
    build(exe, observer)
    row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
    row[0], row[1] = 30126424, -3
    seen = set()
    for arm, j, delay, old, ids, mat, e, target, emitted in capture(d, exe, row):
        assert delay == -10
        assert old[2] == ([40, 45] if j == 8 else [1, 1])
        assert (target^emitted).bit_count() == (16 if j == 8 else 0)
        assert abs(old[-1] - (0.00544977 if j == 8 else 0)) < 1e-8
        seen.add((arm, j))
        np.savez(d/f'interval604ce-{arm}-{j}.npz', ids=ids, mat=mat, energy=e,
                 target=target, emitted=emitted, delay=delay)
        outcomes = np.array(list(audit(ids.tolist(), mat, e, target, emitted)))
        print(arm, j, delay, len(e), old[:3], 'wins', np.flatnonzero(outcomes[:, 0]==1).tolist(),
              'flips', np.flatnonzero(outcomes[:, 2]<0).tolist(), 'best rank',
              outcomes[:, 0].min(), 'min gaps', outcomes[:, 2:].min(0), flush=True)
        if j == 8 and arm == 0:
            print('ranks and errors', outcomes[:, :2].astype(int).T.tolist())
    assert seen == {(a, j) for a in (0, 1) for j in (3, 4, 8)}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
