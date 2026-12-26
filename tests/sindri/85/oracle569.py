"""569: scorer-only noiseless forward positive control on 568 support.

Not a receiver candidate: use known synthesized true symbols solely to
construct a noiseless same-operator observation and test loss from erased
frames, inversion and FEC. Also compare observed bracketed raw data. The
same shape/lag/qualification and missing-frame support, ridge and FEC are
frozen. A noiseless success cannot imply integrity or channel validity.
"""
import argparse
from pathlib import Path
import numpy as np
import payload564 as p
import bracket568 as b

def scorer(exe):
    def score(ob,ref,tx):
        start,replay,blk,ea,eb=ob['key']
        rt=ref[(blk-1)*6912:blk*6912]
        if replay!=1 or blk!=2 or len(rt)!=6912:
            return dict(start=start,replay=replay,block=blk,skip=True)
        arr=[np.zeros((9,256,3)) for _ in range(3)]
        frames=ob['frames'];n=0;cond=[];mismatch=[]
        for f,fr in sorted(frames.items()):
            if f+1 not in frames:continue
            nxt=frames[f+1]
            if min(fr['fit'])<.4 or nxt['fit'][0]<.4:continue
            G=b.interp(fr,nxt)
            if G is None:continue
            H=b.hmat(fr['g']);y=fr['y'];j=f-(blk-1)*9
            x=tx[f];assert len(x)==256
            # 0 observed bracket; 1 exactly modeled noiseless bracket;
            # 2 exactly modeled noiseless prior. No oracle used in 0.
            arr[0][j]=b.inversion(G,y,fr['fit'][0])
            arr[1][j]=b.inversion(G,G@x,fr['fit'][0])
            arr[2][j]=b.inversion(H,H@x,fr['fit'][0])
            cond.append(float(np.linalg.cond(G,2)))
            mismatch.append(float(np.linalg.norm(y-G@x)/np.linalg.norm(y)))
            n+=1
        words=[b.decode(exe,a) for a in arr] if n else []
        errors=[sum(x!=y for x,y in zip(word,rt)) for word in words]
        return dict(start=start,replay=replay,block=blk,skip=False,n=n,
            errors=errors,usable=[int((a[:,:,2]>0).sum()) for a in arr],
            cond_min=None if not n else min(cond),cond_max=None if not n else max(cond),
            residual_min=None if not n else min(mismatch),residual_max=None if not n else max(mismatch))
    return score

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--traces',required=True,type=Path);a.add_argument('--decoder',required=True,type=Path)
    a=a.parse_args();p.summarize(a.traces.resolve(),scorer(a.decoder.resolve()))
if __name__=='__main__':main()
