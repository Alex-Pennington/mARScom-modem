# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay the second pass with diagnostic training only. No output changes."""
from collections import Counter
from train603c import closed,rake
from frames604fy import f,h,np,report


def decode(word,corr,used):
    bits=closed(rake(corr,used,h.labels(word)))
    return np.packbits(bits).tobytes().hex()


def edits(word):
    return [f'{int(word,16)^(1<<i):010x}' for i in range(40)]


def controls(target,options):
    f.fr.summarize(target,options)
    nearest=min(options,key=lambda r:(f.fr.t.distance(target,r[0]),r[0]))
    return options[::384]+[nearest]


def check(seed,record):
    target,options,shared,corr,used,raw=record
    panel=controls(target,options)
    assert len(panel)==5
    near=panel[-1][0]
    for index,(name,obs) in enumerate([('native',corr),('flat',raw)],1):
        for row in panel:
            assert decode(row[0],obs,used)==row[index],(seed,name)
        truth=decode(target,obs,used)
        results=Counter(f.fr.t.distance(target,decode(w,obs,used)) for w in edits(target))
        assert sum(results.values())==40
        print(seed,name,'controls',len(set(panel)),'nearest',
              f.fr.t.distance(target,near),f.fr.t.distance(target,panel[-1][index]),
              'exact teacher errors',f.fr.t.distance(target,truth),
              'edit errors',sorted(results.items()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(check)
