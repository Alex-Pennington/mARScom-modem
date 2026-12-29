"""Audit the frozen terminal action on the one-bit pairs with release boundaries."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import twins843
from twin862 import CASES, pair
from tail859 import native, PIN
from unmarked850 import load_core, bits, changes, require, decode


def assess(core,exe,r,data):
    p,soft = r['p'],r['soft']
    u = [x for t in soft for x in core.combine(list(zip(p,t,strict=True)))]
    raw = native(exe,u)
    truth = bits(data)
    end = 1912 if r['marked'] else -1
    base = core.replay(soft,p)
    alt,t = core.terminal(core,soft,p,base)
    # Recover the edit from the selected arm and check it independently.
    edited = u
    if base[1] or t:
        if base[1]:
            require(t is None and len(base[1])==1,'exclusive')
            i,a,b,_,_,prior = base[1][0]
        else:
            i,a,b,_,prior,_,apply = t
            require(apply and core.terminal(core,soft[:11],p,base)==(alt,t),'terminal')
        require(i==9 and prior==0,'boundary')
        edited = u[:3240]+core.combine(core.window(soft[9],soft[10],p),a,b)+u[3960:]
    final = native(exe,edited)
    early = decode(edited[:3960])
    require(len(early)==1946 and final[:1946]==early and final[:len(alt)]==alt,'decision')
    require(final[:1616]==raw[:1616] and core.marker(final)==core.marker(early)==end,'release')
    original = final if base[1] else raw
    require(original[:len(base[0])]==base[0],'original binding')
    errors = [len(changes(x[:len(truth)],truth)) for x in (raw,original,final)]
    print(r['seed'],len(data),r['label'],errors,'end',end,'terminal',t,
          'native ok',r['h']['stream_ok'],flush=True)
    require(not errors[-1] and (r['label']=='step' or (final==raw and not t)),'integrity')


if __name__=='__main__':
    core = load_core(Path(sys.argv[1]).resolve())
    rows = [json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines()]
    keys = [(s,d,k) for s,i in CASES for d in pair(s,i) for k in ('full','step')]
    twins843.PIN = PIN
    with TemporaryDirectory() as tmp:
        exe = twins843.build(Path(tmp))
        for r,(s,d,k) in zip(rows,keys,strict=True):
            require((r['seed'],r['marked'],r['label'],r['sigma'],r['shift'])==
                    (s,len(d)==239,k,9000,180960),'identity')
            assess(core,exe,r,d)
