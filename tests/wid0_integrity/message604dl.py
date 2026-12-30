# SPDX-License-Identifier: GPL-3.0-or-later
"""End-to-end blind veto, temporary synthetic Short stock build only."""
from short604dk import Path, sys, cells, select
from fragment604ac import kit, build, replay, patch
from fourth604dj import fragment604ac, arguments


def integrate(f):
    src = f.read_text()
    k = 'inline std::vector<int> walsh_recover('
    header = src[src.index(k):src.index('    auto pack = []', src.index(k))]
    header = header.replace(k, 'inline double fixed604dl(uint64_t word604, ')
    header = header.replace('std::abs(delay) + timing_radius', '24 + timing_radius')
    header = header.replace('if (count < step) return original;', 'if (count < step) return 0.;')
    assert '24 + timing_radius' in header and 'return original;' not in header
    kit.replace(f, k, header+'    return score(word604);\n}\n\n'+k)
    point = '    std::vector<int> result(channels);'
    kit.replace(f, point, r'''
    if(!flat604 && initial != best.second){
        auto peak604 = [&](uint64_t word){
            double top = -1.;
            int index = 0;
            for(int lag=-24;lag<=24;lag++){
                if(!lag) continue;
                double q = fixed604dl(word,in,block,timing,lag,s1,s2,code,original,increment);
                if(!std::isfinite(q)) std::abort();
                if(q>top){top=q; index=lag;}
            }
            return std::make_pair(top,index);
        };
        const auto a = peak604(initial), b = peak604(best.second);
        const double delta = b.first - a.first;
        std::fprintf(stderr,"VetoDL %ld %d %d %a\n",
            long((block-in.start_sym)/(40*kWalshLen)),a.second,b.second,delta);
        if(delta < -1e-10) return original;
    }
''' + point)


def verdict(ref, old, new):
    if old[:5] != new[:5] or len(old[-1]) != len(new[-1]):
        return 'endpoint-change'
    if old[-1] == new[-1]:
        return 'same-exact' if old[-1] == ref else 'same-wrong'
    if old[-1] == ref:
        return 'loss'
    return 'repair' if new[-1] == ref else 'changed-wrong'


def check(d, exe, order, record):
    t, truth, records = record
    with patch.object(fragment604ac, 'args', arguments):
        base, _ = replay(d, d/'baseline', (t, order))
        obs, lines = replay(d, exe, (t, order))
    assert base[:2] == obs[:2] and truth == base[1]
    old, flat = base[2]
    new, untouched = obs[2]
    assert flat == untouched
    assert list(old) == records[0][:5]+records[0][-1:]
    assert old[:3] == (1, 1, 1) and old[3] == len(truth)*4
    traces = [s.split() for s in lines if s.startswith('VetoDL ')]
    calls = [(int(j), int(a), int(b), round(float.fromhex(gap), 9))
             for _, j, a, b, gap in traces]
    errors = [(int(r[-1], 16)^int(truth, 16)).bit_count()
              if len(r[-1]) == len(truth) else None for r in (old, new)]
    print(t[0], verdict(truth, old, new), errors, calls, flush=True)


def roster(root):
    groups = list(cells(root))
    discovery = [(o, r) for o, r in select(groups)
                 if r[0][0] in (4807680, 4906657, 4803986)]
    controls = [(o, rows[1]) for o, _, _, rows in groups]
    rows = discovery+controls
    assert len({r[0][0] for _, r in rows}) == len(rows) == 11
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    exe = d/'message604dl'
    build(exe, integrate)
    for order, record in roster(root):
        check(d, exe, order, record)
