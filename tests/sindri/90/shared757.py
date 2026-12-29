"""Compare the errors common to all local timing choices with the intact decode."""
from pathlib import Path
import sys

import fraction754 as sim
from shift656 import replace_once

CONTROLS = {(7540102,'center',0.),(7540102,'center',.45),
            (7540102,'late',0.),(7540101,'center',.45)}


def select(log):
    sim.check(log)
    records = {}
    for line in log.read_text().splitlines():
        if not line.startswith('test '):
            continue
        _,s,arm,d,*values = line.split()
        key = int(s),arm,float(d)
        if arm=='full' or key in CONTROLS or (values[0]=='1' and values[4]=='0'):
            records[key] = tuple(map(int,values[:6]))
    assert set(CONTROLS)<=records.keys()
    assert sum(v[0] and not v[4] for v in records.values())==7
    return records


TRIAL = """
        def errors(payload):
            return {8*j+k for j,(b,v) in enumerate(zip(payload,a.truth,strict=True))
                    for k in range(8) if (b^v)&(1<<k)}
        flag,stock,sc,n,hit,_ = records[case]
        assert (flag,stock,sc,n,hit)==(int(new is not None),int(raw==a.truth),rc,
                len(set(p for p,f in options)),int(any(p==a.truth for p,f in options)))
        if label=='full':
            intact = errors(raw)
            intact_delay = delay
            continue
        assert delay==intact_delay
        with np.load(Path(saved)/f'{a.seed}-{label}-{delay}.npz',allow_pickle=False) as archive:
            assert int(archive['loc'])==new
            assert np.array_equal(archive['observed'],xobs)
            assert np.array_equal(archive['templates'],list(templates.values()))
            assert np.array_equal(archive['flags'],[[f if p==v else -1 for v,f in options]
                                                   for p in templates])
            assert np.array_equal(archive['correct'],[p==a.truth for p in templates])
        sets = [errors(p) for p,f in options]
        common = set.intersection(*sets)
        union = set.union(*sets)
        print('overlap',*case,len(intact),len(common),len(common & intact),
              len(common-intact),len(intact-common),len(union),
              min(map(len,sets)),max(map(len,sets)),sum(f for p,f in options),
              sum(i>=1536 for i in common),flush=True)
"""


def run(repo,job,timing,fixed,cache,log):
    records = select(log)
    prefix,sep,_ = sim.TRIAL.partition('        flags = ')
    assert sep
    prefix = replace_once(prefix,'        raw,rc = decode(xobs)',
        '        case = a.seed,label,delay\n        if case not in records:\n            continue\n        raw,rc = decode(xobs)')
    sim.TRIAL = '        records='+repr(records)+'\n        saved='+repr(str(cache))+'\n'+prefix+TRIAL
    sim.FRESH = [(kind,s) for kind,s in sim.FRESH if any(k[0]==s and v[0] for k,v in records.items())]
    sim.run(repo,job,timing,fixed)


def check(log,results):
    keys = {k for k,v in select(log).items() if v[0]}
    groups = {True:[],False:[]}
    for line in results.read_text().splitlines():
        if not line.startswith('overlap '):
            continue
        _,s,arm,d,*v = line.split()
        k = int(s),arm,float(d)
        keys.remove(k)
        old,common,shared,added,missing,union,lo,hi,clean,tail = map(int,v)
        assert common==shared+added and old==shared+missing
        assert 0<=tail<=common<=lo<=hi<=union and 0<=clean<=3
        assert (lo==0)==(k in CONTROLS)
        groups[k in CONTROLS].append([common>0,old,common,shared,added,missing,tail])
        print(line)
    assert not keys
    for control,rows in groups.items():
        print('controls' if control else 'missing',len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
