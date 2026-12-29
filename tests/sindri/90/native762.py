"""Decode saved observations with strictly separated fitting and attribution."""
import inspect
from pathlib import Path
import sys

import depth759
import fit740
import flat761
import replay738
import soft671 as base

DRIVER = """
fs = 48000
assert len(a.truth)==240
for arm in arms761:
    target = a.truth[:120] if arm=='short' else a.truth
    with np.load(Path(cache)/f'{a.seed}-{arm}.npz',allow_pickle=False) as f:
        observed = array.array('h',f['observed'].tolist())
    raw,sc = decode(observed)
    prediction = pins[a.seed,arm]
    if prediction is None:
        bad,clean = raw,sc
    else:
        loc,minimum = prediction
        decoded = {}
        def test(where,value):
            key = (where,value)
            if key not in decoded:
                pcm = invert(observed,where,value) if value>0 else fitted(observed,where)
                decoded[key] = decode(pcm)
            return decoded[key]
        bad,clean = test(loc,minimum)
    print('pair',a.seed,arm,len(raw),sc,len(bad),clean,len(bad-raw),len(raw-bad),flush=True)
    if bad and prediction is not None and arm.isdigit():
        for name,where,value in [('location',19516,minimum),('minimum',loc,int(arm)/1000),
                                 ('both',19516,int(arm)/1000)]:
            oracle,oc = test(where,value)
            print('cause',a.seed,arm,name,len(oracle),oc,len(oracle-raw),flush=True)
"""


def run(repo,job,cache):
    pins = {}
    import numpy as np
    for s in flat761.SEEDS:
        for arm in flat761.ARMS:
            with np.load(cache/f'{s}-{arm}.npz',allow_pickle=False) as f:
                fit,gap = flat761.compare(f['observed'])
            pins[s,arm] = fit if gap is not None and gap>0 else None
            assert (pins[s,arm] is None)==(arm in flat761.CONTROLS)
    base.CASES = [('clean/C12800US/hold'+str(s) if s%2 else 'noise/C12800US/hold'+str(s),s)
                  for s in flat761.SEEDS]
    helper = replay738.HELPER.replace('a.truth','target').replace('== 1920','== 8*len(target)')
    weights,_ = fit740.design()
    base.COMPARE = ''
    base.DRIVER = ('import numpy as np\ncache='+repr(str(cache))+'\npins='+repr(pins)
                   +'\narms761='+repr(flat761.ARMS)+'\nweights='+repr(weights.tolist())+'\n'
                   +helper+inspect.getsource(fit740.fitted)+inspect.getsource(depth759.invert)+DRIVER)
    compile(base.DRIVER,'native762','exec')
    base.run(repo,job)


def check(log):
    pending = {(s,k) for s in flat761.SEEDS for k in flat761.ARMS}
    causes = set()
    groups = {k:[] for k in flat761.ARMS}
    extra = {}
    for line in log.read_text().splitlines():
        kind,s,k,*values = line.split()
        key = int(s),k
        if kind=='pair':
            pending.remove(key)
            old,sc,new,nc,added,removed = map(int,values)
            assert {sc,nc}<={0,1} and new-old==added-removed
            assert 0<=added<=new and 0<=removed<=old
            if k in flat761.CONTROLS:
                assert old==new and sc==nc and not (added or removed)
            elif new:
                causes.update((key,v) for v in ('location','minimum','both'))
            groups[k].append([old==0,new==0,old>0 and not new,old==0 and new>0,
                              old>0 and sc,new>0 and nc,old,new,added,sc!=nc])
        else:
            assert kind=='cause'
            label,n,c,a = values
            causes.remove((key,label))
            assert 0<=int(a)<=int(n) and int(c) in (0,1)
            extra.setdefault(label,[]).append([n=='0',int(n),int(a)])
    assert not pending and not causes
    for label,rows in (groups|extra).items():
        print(label,len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
