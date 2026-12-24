# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep a stock word if it beats the nominated alternative at any clock.
Compare to the two earlier proposals on identical private observations."""
import sys
import json
import numpy as np
from neighbor530 import folds,decide
from gate530 import (archive,fresh,read,root,grid,changed,proposed,support,
                     replay,outcome,capture)
from verify529 import metrics


def choices(seed,stock,traces,blocks):
    if not blocks:
        return {},{},{}
    original = proposed(seed,blocks,traces) if min(support(seed)[1])>0 else {}
    strict,paired = {},{}
    if min(folds(seed))>0:
        for i in blocks:
            old,pick,_,winners,_,_ = decide(seed,i,traces,stock[3])
            if old==pick:
                continue
            if len(set(winners))==1:
                strict[i] = old,pick
            z = grid(seed,'stock',i)
            margins = metrics(z,pick)[3:]-metrics(z,old)[3:]
            print(seed,i,'against stock',np.round(1000*margins,4),flush=True)
            if min(margins)>1e-10:
                paired[i] = old,pick
    return original,strict,paired


def test(seed,incremental=False):
    _,[stock],traces = read(seed)
    blocks = changed(seed,stock,traces)
    plans = choices(seed,stock,traces,blocks)
    # Prior replays already tested original and unanimous edits on the archive.
    if incremental and plans[2] in plans[:2]:
        print(seed,'same as prior arm',plans.index(plans[2]),list(plans[2]),flush=True)
        return
    cache = {():stock}
    outputs = [stock]
    for changes in plans:
        key = tuple(sorted(changes.items()))
        if key not in cache:
            cache[key] = replay(seed,stock,changes)
        outputs.append(cache[key])
    path = root/str(seed)
    mode = json.loads((path/'receiver').read_text())[0][8]
    label = (path/'reference').read_text()
    details = [outcome(row,label,mode) for row in outputs]
    print(seed,mode,blocks,'edits',[list(x) for x in plans],
          ''.join(x[0] for x in details),[x[1] for x in details],flush=True)


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        for args in [*archive(),*fresh()]:
            test(args[2],True)
        for seed in range(5301201,5301207):
            test(seed,True)
    elif sys.argv[1:]==['fresh']:
        from challenge530 import cases
        for case in cases():
            capture(*case)
            test(case[2])
    else:
        raise ValueError(sys.argv[1:])
