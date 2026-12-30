# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare full coherent lists by worst omission, retaining native on a tie."""
from quarters604ak import Path,sys,fit,pack,instrument,contrast,kit

CONTROLS = {
    'arm':((4810230,-5,75,20,1,0,2700,'dual',1),5,384),
    'x86':((4900787,-1,-75,-20,1,6,2700,'dual',2),1,304),
}


def choose(old,base,parts,cv):
    assert set(parts)==set(cv)|{old}
    if old in cv:
        assert cv[old]==base
    margins = {w:min(contrast(parts[old],parts[w],v-base)[1]) for w,v in cv.items()}
    value,winner = max((v,w) for w,v in margins.items())
    return (winner if value>0 else old),margins


def audit(log,i,j,arm,truth):
    positions = [x.split()[2] for x in log if x.startswith(f'Index {i} ')]
    assert len(positions)==arm[4]
    p = positions[j]
    def lines(name):
        return [x.split()[3:] for x in log if x.startswith(f'{name} {i} {p} ')]
    raw, = lines('Trial')
    old = int(raw[0])
    assert old==pack(arm[-1],j)
    base = float.fromhex(lines('BaseCV')[0][0])
    cv = {int(w):float.fromhex(v) for w,v in lines('CV')}
    parts = {int(w):list(map(float.fromhex,v)) for w,*v in lines('Parts')}
    assert len(cv)==1536 and len(lines('Parts'))==1537
    win,m = choose(old,base,parts,cv)
    ref = pack(truth,j)
    print(i,j,'positive',sum(v>0 for v in m.values()),'best',round(max(m.values()),9),
          'truth',round(m[ref],9) if ref in m else 'absent',
          'errors',(ref^old).bit_count(),(ref^win).bit_count(),flush=True)


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    fit.build(d/'worst',instrument)
    for name in [*fit.TARGETS,*CONTROLS]:
        if name in CONTROLS:
            row,j,bits = CONTROLS[name]
        else:
            j = fit.TARGETS[name]
            row = list(dict(fit.cases())[name])
            if name=='control2':
                row[4] = 1
        base,_ = fit.replay(d,d/'baseline',row)
        actual,log = fit.replay(d,d/'worst',row)
        assert base==actual
        _,truth,(a,b) = actual
        if name in CONTROLS:
            assert a[:4]==(1,1,1,bits) and a[-1]==truth
        else:
            n = 15 if name=='control2' else fit.EXPECTED[name]
            assert a==b and (int(truth,16)^int(a[-1],16)).bit_count()==n
        print(name,flush=True)
        for i,arm in enumerate((a,b)):
            assert arm[:4]==(1,1,1,len(truth)*4)
            audit(log,i,j,arm,truth)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
