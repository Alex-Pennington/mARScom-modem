# SPDX-License-Identifier: GPL-3.0-or-later
"""Classify the known rolling failures by terminal agreement on saved metrics."""
from transfer1088 import Path,sys,np,winners,observe,switches
from locate1032 import metrics
from switch1087 import differences


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        truth = int.from_bytes((folder/(key+'.cache')).read_bytes()[:240],'little')
        _,half = metrics(folder,folder,key,'.cache',True)
        pair = []
        for j in (0,1):
            v = np.clip(np.delete(half,j,axis=1).sum(1),-127,127).tolist()
            h = winners(v)
            a,b,_ = observe(v,1920)
            assert len(a)==len(b)==1920
            assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
            assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
            emitted,late = [sum(int(x)<<i for i,x in enumerate(seq)) for seq in (a,b)]
            pair.append((emitted,late))
            assert (emitted^truth).bit_count()==(9 if seed==9680101 else 0)
            print(seed,j,differences(emitted,truth,1920),differences(late,truth,1920),
                  list(switches(h,emitted,truth,1920)))
        print('identical rolling / terminal',*[a==b for a,b in zip(*pair)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
