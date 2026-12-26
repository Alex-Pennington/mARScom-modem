# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective delay sensitivity. Never emit a word or advance the parser.
Keep each clip's preceding-word frequency, sample grid and union fixed.
"""
from previous544 import (Path, patch, passband533, estimate, BANDS, grid, passes,
                         matrix, times, profile, shifted, proposals, np, reference)
from nested544 import nested
from entry544 import gate

CASES = [(5420502,5,5441006),(5420505,1,5441002),
         (5420502,5,5441005),(5420505,1,5441001)]


def archive(s,seed):
    folder = Path('acquisition544')/str(seed)
    with patch.object(passband533,'ROOT',folder):
        r = passband533.read(s)
    return folder,r,estimate(r)


def freeze(s,i,seed):
    folder,r,fits = archive(s,seed)
    b,_,d,_,_ = fits[-1]
    assert all(row[0]==b for row in fits) and BANDS[b]==(450,2550)
    delays = sorted({float(x) for row in fits for x in row[1:3]})
    z = grid(s,i,folder,'stock')
    prev = grid(s,i-1,folder,'stock')
    agreed = passes(s,i-1,folder,'stock')
    native = passes(s,i,folder,'stock')
    assert z.lag and len(set(agreed))==1
    neighbor = shifted(prev,BANDS[b],r.frequency,d,0)
    hz,_,_ = profile(matrix(neighbor,agreed[0]),prev.y[1],times(prev),2,np.arange(-24,25)/8)
    assert abs(hz)<3
    rot = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    pools,models = {},{}
    for lag in delays:
        banks = [shifted(z,BANDS[b],r.frequency,lag,j) for j in (-1,0,1)]
        pools[lag] = proposals(z,banks,rot,z.y,True)
        models[lag] = banks[1]
        models[lag].y = z.y*rot
    words = np.unique(np.concatenate([np.asarray(native)]+sum(pools.values(),[])))
    print(seed,'entry',gate(s,seed),'freq',hz,'all fit',d,'union',len(words),
          'folds',[(int(t[1]),float(t[2])) for t in fits[:4]],flush=True)
    return models,pools,words,r.frequency+hz,d


def support(pools,w):
    return ''.join(str(int(any(w in p for p in pools[k::2]))) for k in (0,1))


def compare(v,refit,j):
    gap = v-v[:,j:j+1]
    score = gap.sum(2)
    score[:,j] = np.inf
    deleted = score-np.maximum(0,gap.max(2))
    full = refit-refit[:,j:j+1]
    full[:,j] = np.inf
    a,l,k = np.unravel_index(full.argmin(),full.shape)
    return score,deleted,full,(a,l,k)


def audit(s,i,seed):
    models,pools,words,f,d = freeze(s,i,seed)
    truth = reference(s,i)
    assert truth in words
    j = int(np.flatnonzero(words==truth)[0])
    def coverage(w):
        return [support(p,w) for p in pools.values()]
    print('truth native/translated',coverage(truth),flush=True)
    rivals = []
    for lag,m in models.items():
        v,refit = nested(m,words,f)
        assert np.isfinite(v).all() and np.isfinite(refit).all()
        score,deleted,full,(a,l,k) = compare(v,refit,j)
        rival = int(words[l])
        if rival not in rivals:
            rivals.append(rival)
        print(seed,lag,'rank',((score<0).sum(1)+1).tolist(),
              'minimum nominal, drop, refit',np.round([score.min(),deleted.min(),full.min()],5),
              'rival',rivals.index(rival),'errors',(rival^truth).bit_count(),
              'model/drop',int(a),int(k),'support',support(pools[lag],rival),flush=True)
        if lag==d:
            print('all fit per model',np.round(deleted.min(1),5),np.round(full.min((1,2)),5),
                  'rival coverage',coverage(rival),flush=True)
    return rivals


if __name__=='__main__':
    for case in CASES:
        audit(*case)
