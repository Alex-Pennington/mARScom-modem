# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove only the two shared coded observations on saved playback metrics."""
from joint1094 import Path,sys,metrics,np,winners,path_cost,FIVE,THREE,delta,interaction


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        truth = [(raw[i//8]>>(i%8))&1 for i in range(1920)]
        a,b,c = [delta(truth,p) for p in (FIVE,THREE,FIVE|THREE)]
        shared = np.flatnonzero((a!=0)&(b!=0))
        assert shared.tolist()==[1324,1325]
        _,half = metrics(folder,folder,key,'.cache',True)
        for col in (1,0,None):
            rows = half if col is None else np.delete(half,col,axis=1)
            v = np.clip(rows.sum(1),-127,127)
            previous = interaction(a,b,c,v)[0][-1]
            v[shared] = 0
            gaps,cross = interaction(a,b,c,v)
            assert cross==0 and gaps[-1]==previous
            soft = v.tolist()
            h = winners(soft)
            errors = [j for j,x in enumerate(truth) if (h[-1]>>j)&1!=x]
            ref = (h[-1]>>1920)<<1920 | int.from_bytes(raw,'little')
            cost = lambda x:path_cost(soft,x,len(h)-1)
            assert cost(ref^sum(1<<i for i in FIVE|THREE))-cost(ref)==previous
            win = cost(h[-1])-cost(ref)
            assert win<=min(0,*gaps)
            print(seed,col,gaps,win,errors)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
