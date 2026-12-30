# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace only rolling traceback in saved projections, with full-half control."""
from lag1076 import np,Path,sys,pinned,donors,Random,common,packed,errors
from support929 import observe


def pair(rows):
    a,b,_ = observe(np.clip(rows.sum(1),-127,127).tolist(),1920)
    return packed(a),packed(b)


def check(folder,key):
    data = pinned(folder,key)
    truth = Random(int(key.split('-')[0])).randbytes(240)
    before,after = {},{}
    changes = []
    for name,c,rows in donors(data):
        a,b = pair(rows)
        before[name],after[name] = (c,a),(c,b)
        if a!=b:
            changes.append((name,errors(truth,a),errors(truth,b)))
    assert len(before)==14
    old,new = common(before),common(after)
    assert old=={truth}
    print(key,changes,'lost',int(truth not in new),'terminal',
          sorted(errors(truth,w) for w in new),'half',
          [errors(truth,w) for w in pair(data[1])],flush=True)


def report(folder,fresh):
    for seed in (10500102,10500101):
        check(folder,f'{seed}-0')
    for seed in (10690101,10690102):
        for label in ('noise','intact'):
            check(fresh,f'{seed}-{label}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
