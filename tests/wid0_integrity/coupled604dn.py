# SPDX-License-Identifier: GPL-3.0-or-later
"""End-to-end check of previous recovery delay support, temporary Short builds."""
from message604dl import (Path, sys, kit, build, integrate, cells, select, patch,
                          fragment604ac, arguments, replay, verdict)

KNOWN = (4807680, 4906657)
UNSEEN = (4808480, 4902755, 4807557, 4901004, 4807535, 4807527)


def coupled(f):
    integrate(f)
    key = 'inline std::vector<int> walsh_recover('
    kit.replace(f, key, key+'int& previous604, ')
    kit.replace(f, '    int recovery_delay = 0;', '    int recovery_delay = 0, prior604 = 0;')
    kit.replace(f, 'refined = walsh_recover(in,', 'refined = walsh_recover(prior604,in,')
    kit.replace(f, '        if(delta < -1e-10) return original;', r'''
        auto supported = [&](uint64_t word){
            double top = -1.;
            for(int lag : {previous604, -previous604}){
                double q = fixed604dl(word,in,block,timing,lag,s1,s2,code,original,increment);
                if(!std::isfinite(q)) std::abort();
                top = std::max(q, top);
            }
            return top;
        };
        const double other = previous604 ? supported(best.second)-supported(initial) : 0.;
        bool take = delta < -1e-10 && (!previous604 || other < -1e-10);
        std::fprintf(stderr,"PriorDN %d %a %d\n",previous604,other,int(take));
        previous604 = b.second;
        if(take) return original;''')


def roster(root):
    groups = list(cells(root))
    known = {r[0][0]: (o, r) for o, r in select(groups)}
    rest = {r[0][0]: (o, r) for o, _, _, rows in groups for r in rows[4:]}
    assert set(UNSEEN).isdisjoint(known) and len(set(UNSEEN)) == 6
    return [known[s] for s in KNOWN]+[rest[s] for s in UNSEEN]


def trace(lines):
    changes = [s.split()[1:] for s in lines if s.startswith('VetoDL ')]
    checks = [s.split()[1:] for s in lines if s.startswith('PriorDN ')]
    previous, rows = 0, []
    for (j, a, b, g), (prev, h, take) in zip(changes, checks, strict=True):
        assert int(prev) == previous
        gap, other = float.fromhex(g), float.fromhex(h)
        assert int(take) == (gap < -1e-10 and (not previous or other < -1e-10))
        rows.append((int(j), int(a), int(b), round(gap, 9),
                     None if not previous else round(other, 9), int(take)))
        previous = int(b)
    return rows


def check(d, exe, order, record):
    t, ref, records = record
    with patch.object(fragment604ac, 'args', arguments):
        base, _ = replay(d, d/'baseline', (t, order))
        obs, lines = replay(d, exe, (t, order))
    assert base[:2] == obs[:2] and ref == base[1]
    assert base[2][1] == obs[2][1]
    old, new = base[2][0], obs[2][0]
    assert list(old) == records[0][:5]+records[0][-1:]
    assert old[:3] == (1, 1, 1) and old[3] == len(ref)*4
    errors = [(int(r[-1], 16)^int(ref, 16)).bit_count()
              if len(r[-1]) == len(ref) else None for r in (old, new)]
    print(t[0], verdict(ref, old, new), errors, trace(lines), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    exe = d/'coupled604dn'
    build(exe, coupled)
    for order, record in roster(root):
        check(d, exe, order, record)
