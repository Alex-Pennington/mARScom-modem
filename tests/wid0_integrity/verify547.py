# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent numerical checks for ranking and nested gain exclusion."""
from projection547 import clips, paths, np, observed_fit, rank_word
from null547 import refits, features, design, times, white
from history547 import previous


def check_rank(clip, weighted):
    q,_ = observed_fit(clip,1,weighted,clip.y)
    rank = rank_word(q,clip.truth)
    for width in (8,16,32,64,128):
        words,_,v = paths(q,width)
        idx = np.flatnonzero((words @ (1<<np.arange(40))) == clip.truth)
        if idx.size and v.reshape(64,width)[:,-1].max() < v[idx.item()]-1e-8:
            assert 1+int((v>v[idx.item()]+1e-8).sum()) == rank
            print(clip.p.seed,weighted,'rank',rank,'certified width',width,flush=True)
            return
    raise AssertionError('uncertified rank')


def check_refit(clip):
    z, y, f = clip.z,clip.y,clip.freq
    prior = previous(clip.p,z,f)
    values,_ = refits(z,y,f,prior)
    k = z.start+np.arange(len(y))
    avg = z.bank.mean(1)
    common = avg.sum(0).T
    rows = np.column_stack([design(common,times(z)),y])
    for j,drop in [(0,1),(2,0),(11,35),(38,37),(39,38),(17,19)]:
        keep = np.ones(len(y),bool)
        for h in (j,drop):
            keep &= (k<64*h-z.guard)|(k>=64*(h+1)+z.guard)
        data = []
        for h in range(40):
            use = keep & (k//64==h)
            if use.any():
                data.append(white(int(use.sum()),f) @ rows[use])
        x = np.vstack(data)
        a = x.conj().T @ x + prior[0]
        coef = np.linalg.solve(a[:-1,:-1]+np.eye(len(a)-1)*prior[1],a[:-1,-1])
        take = k//64==j
        g = features(times(z)[take]) @ coef.reshape(2,-1).T
        bank = (z.bank[j]-avg[j]).transpose(0,2,1)[:,take]
        pred = ((bank+common[take])*g).sum(2)
        score = -(abs(white(int(take.sum()),f) @ (y[take]-pred).T)**2).sum(0)
        np.testing.assert_allclose(score,values[drop,j],rtol=1e-9,atol=1e-8)
    print('direct mask checks passed',flush=True)


if __name__ == '__main__':
    for clip in clips():
        check_rank(clip,False)
        check_rank(clip,True)
        check_refit(clip)
