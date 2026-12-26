# SPDX-License-Identifier: GPL-3.0-or-later
"""Labelled attribution on one fixed pair. Drop test 10 throughout.
Isolate deleting its training samples from clipping its neighbors.
Hold the noisy lock, rotation and normalization fixed within each clip.
"""
from tempfile import TemporaryDirectory
from noise537 import DEST, run
from delay545 import CASES, archive, freeze, grid, matrix, times, np, reference, Path, patch
from rival545 import common, whitening, design, json, os


def components(s,i,seed,m,f):
    folder,r,_ = archive(s,seed)
    t,order,noise,sha,[stock] = json.loads((folder/str(s)/'receiver').read_text())
    assert seed==noise
    parts = []
    with TemporaryDirectory(dir=DEST) as name:
        tmp = Path(name)
        (tmp/str(s)).mkdir()
        for part in (0,1):
            tag = f'part{part}'
            with patch.dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed),SHIFT524='0',
                            TRACE529=str(tmp/str(s)/tag),PART537=str(part)):
                digest,(_,_,[out]),_ = run(t,order,tmp/'audio',False,DEST/'probe')
            assert digest==sha and out==stock
            z = grid(s,i,tmp,tag)
            assert (z.start,z.guard)==(m.start,m.guard)
            parts.append(z.y*np.exp(-2j*np.pi*(f-r.frequency)*times(m)*1280/4800))
    np.testing.assert_allclose(parts[0]+parts[1],m.y,atol=1e-8,rtol=0)
    return np.column_stack((parts[0][1],m.y[1]))


def swaps(m,f,pair,obs):
    n = len(obs)
    coord = m.start+np.arange(n)
    frame = coord//64
    t = times(m)
    x = m.bank.mean(1).sum(0).T
    train = np.column_stack((x,x*t[:,None],obs))
    tests = [matrix(m,w) for w in pair]
    filters = {}
    def white(mask):
        count = mask.sum()
        if count not in filters:
            filters[count] = whitening(count,f,.001)
        return filters[count]
    result = np.zeros((3,40,2,2))
    energy = 0
    for j in range(40):
        mask = frame==j
        w = white(mask)
        y = w@obs[mask]
        energy += np.linalg.norm(y[:,1])**2
        if j==10:
            continue
        models = [w@np.column_stack((u[mask],u[mask]*t[mask,None])) for u in tests]
        for arm,guard in enumerate((None,0,m.guard)):
            use = (coord<64*j-m.guard)|(coord>=64*(j+1)+m.guard)
            if guard is not None:
                use &= (coord<640-guard)|(coord>=704+guard)
            pieces = []
            for q in range(40):
                a = use&(frame==q)
                if a.any():
                    pieces.append(white(a)@train[a])
            a = np.vstack(pieces)
            g,_,rank,_ = np.linalg.lstsq(a[:,:4],a[:,4:],rcond=None)
            assert rank==4
            losses = [np.sum(abs((b@g)[:,:,None]-y[:,None,:])**2,axis=0) for b in models]
            result[arm,j] = losses[1]-losses[0]
    return result*1000/energy


def audit():
    pair = None
    for s,i,seed in (CASES[0],CASES[2]):
        models,_,words,f,d = freeze(s,i,seed)
        m = models[d]
        if pair is None:
            l = common(m,f,design(words),10).sum(0).argmin()
            pair = [reference(s,i),int(words[l])]
            assert int(pair[0]^pair[1]).bit_count()==22
        obs = components(s,i,seed,m,f)
        v = swaps(m,f,pair,obs)
        total = v.sum(1)
        if seed==5441006:
            np.testing.assert_allclose(total[[0,2],1,1],[1.02024,-2.85401],atol=.00001,rtol=0)
        effects = np.diff(v[:,:,1,1],axis=0)
        print('seed, guard, rival listed',seed,m.guard,pair[1] in words)
        print('score-only, remove 10, full guard. Rows clean/noisy training, columns clean/noisy test',
              np.round(total,5))
        print('effect on adjacent, other tests',np.round(np.column_stack(
            [effects[:,[9,11]].sum(1),np.delete(effects,[9,11],1).sum(1)]),5),flush=True)


if __name__=='__main__':
    audit()
