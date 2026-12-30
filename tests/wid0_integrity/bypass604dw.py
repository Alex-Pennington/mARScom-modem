# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnose damage outside native recovery. Local observer only."""
from consensus604dv import (np, sys, Path, kit, build, patch, fragment604ac, arguments,
                            replay, pack, roster, order_words, decide, columns)
from archive604de import observe, parse
from family604dt import CASES, matrix


def stored(d):
    for seed, (blocks, _) in CASES.items():
        before = after = 0
        for j in blocks:
            with np.load(d/f'dq-{seed}-{j}.npz') as z, np.load(d/f'dr-{seed}-{j}.npz') as r:
                native = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
                a, b = map(int, r['words'][-2:])
                words, q = order_words(r['words'].tolist(), r['values'])
                scores = columns(words, native, q, z['corr'], z['used'], z['first'], a)
                leaders, _, choice = decide(words, scores, b)
                target = int(z['target'])
                i = words.index(target)
                np.testing.assert_allclose(np.delete(scores[i]-scores, i, axis=0),
                                           matrix(d, seed, j), rtol=0, atol=1e-12)
            before += (b^target).bit_count()
            after += (choice^target).bit_count()
            print('stored', seed, j, leaders[0] == leaders[1], choice != b,
                  (choice^target).bit_count())
        print('message', seed, before, after, flush=True)


def extra(f):
    observe(f)
    k = '        int Nin = ip->input_bits;'
    kit.replace(f, k, r'''
        std::fprintf(stderr,"GateDW %d %a %d %d %d %d\n",
                     int(flat604),bq,int(weak_block),alt_wins,agreeing,observed);
''' + k)


def check(d, exe, order, record):
    t, truth, arms = record
    seed, row = t[0], (t, order)
    base, _ = replay(d, d/'baseline', row)
    obs, log = replay(d, exe, row)
    assert obs == base and obs[1] == truth
    assert list(obs[2][0]) == arms[0][:5]+arms[0][-1:]
    calls = {x.split()[2] for x in log if x.startswith('Ranked 0 ')}
    stamps = [x.split()[2:] for x in log if x.startswith('GateDW 0 ')]
    trace = [x.split()[2:] for x in log if x.startswith('Trace 0 ')]
    assert len(calls) == arms[0][5] == 1 and len(stamps) == len(trace) == arms[0][4]
    out = []
    for j in range(len(truth)//10):
        pos, stop, first, mid, win = trace[j]
        quality, weak, alt, agree, n = stamps[j]
        bq = float.fromhex(quality)
        assert stop == '0' and int(n) > 0 and int(weak) == (bq < .25)
        assert int(win) == pack(arms[0][-1], j)
        if pos in calls:
            continue
        target = pack(truth, j)
        errors = [(int(v)^target).bit_count() for v in (first, mid, win)]
        c, used, labels, soft = parse(log, 0, j)
        np.savez(d/f'dw-{seed}-{j}.npz', corr=c, used=used, first=labels, soft=soft,
                 target=target, initial=int(first), refined=int(mid), winner=int(win))
        out.append((seed, j, bq, int(agree)/int(n), int(weak), int(alt), errors))
    print(seed, 'other', len(out), 'minima', min(x[2] for x in out), min(x[3] for x in out),
          'errors', [x for x in out if any(x[-1])], flush=True)
    return out


def gaps(rows):
    wrong, = [r for r in rows if r[-1][-1]]
    rest = [r for r in rows if not r[-1][-1]]
    return [(min(r[k] for r in rest)-wrong[k],
             sum(r[k] <= wrong[k] for r in rest)) for k in (2, 3)]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    stored(d)
    exe = d/'bypass604dw'
    build(exe, extra)
    rows = []
    with patch.object(fragment604ac, 'args', arguments):
        for order, record in roster(root):
            rows.extend(check(d, exe, order, record))
    print('non-recovery', len(rows), 'gaps', gaps(rows))
