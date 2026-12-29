"""One intermediate adaptation step, with previously unseen paired controls."""
from array import array
from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from verify831 import render, receive, require

FRESH = (8350101,8350102)
SEEDS = (*FRESH,8300101,8300102,8310101,8310102)


def run(root):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        groups = {}
        for seed in SEEDS:
            data,x,start,end = render(root,work,seed)
            for label,gain in [('clip',1),('scaled',.16)]:
                pcm = x[:]
                pcm[start:end] = array('h',(round(v*gain) for v in x[start:end]))
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                results = [receive(root,work,name,data) for name in ('rx','trial','half835')]
                file,bits,ok,wrong,flags,gates = results[-1]
                require(all(v[0]==file for v in results) and gates[:6]==results[1][5][:6],'control')
                for v in results[:2]:
                    require(all((a[0],a[3],a[5])==(b[0],b[3],b[5])
                                for a,b in zip(gates,v[5],strict=True)),'thresholds')
                exact = [int(v[2] and not v[3]) for v in results]
                group = groups.setdefault(('fresh' if seed in FRESH else 'reused',label),Counter())
                group.update(n=1,stock=exact[0],gain=exact[1],half=exact[2],
                             stock_loss=int(exact[0]>exact[2]),gain_loss=int(exact[1]>exact[2]),
                             wrong_pass=int(ok and wrong>0))
                print(seed,label,[(v[2],v[3],v[5][7][4]) for v in results],
                      [j for j,val in enumerate(flags) if not val],flush=True)
        print({k:dict(v) for k,v in groups.items()})
        print('pass',all(v['half']==v['n'] for v in groups.values()))


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
