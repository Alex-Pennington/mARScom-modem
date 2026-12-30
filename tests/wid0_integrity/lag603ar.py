# SPDX-License-Identifier: GPL-3.0-or-later
"""Signed secondary paths for marker hypotheses after decoding only."""
from paired603aq import (observe,eligible,grade,extract,build,run,Path,sys,
                         TemporaryDirectory)
from restrict603af import panel,change

LAGS = (0,-10,-9,9,10)


def sweep(s):
    k = '            probe603ao(in,pos-nsym*kWalshLen,recovery_timing,in.path_delay(),'
    return change(observe(s),k,r'''
            if(in.path_delay()!=0)std::abort();
            if(r.blocks_decoded==2 || r.blocks_decoded==9 || r.blocks_decoded==10)
              for(int lag:{0,-10,-9,9,10})
                probe603ao(in,pos-nsym*kWalshLen,recovery_timing,lag,
''')


def records(root,d,original):
    a, = [r for r in eligible(root) if r[1][0]==4902351]
    b, = [r for r in panel(root) if r[1][0]==4809155]
    for order,t,truth,arms in (a,b):
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            digest,before,_ = run(args,order,Path(tmp)/'wave',exe=original)
            sha,after,log = run(args,order,Path(tmp)/'wave',True,exe=d/'probe')
        assert digest==sha and before==after and truth==after[1]
        trial, = after[2]
        assert trial[2:4]==[1,len(truth)*4] and trial[-1]==arms[0][-1]
        data = trial[-1]+'4b65a5b2'
        starts = [i for i,l in enumerate(log) if l.startswith('Delay ')]+[len(log)]
        blocks = [2,9,10] if order==2 else [2]
        assert len(starts)==len(blocks)*len(LAGS)+1
        for j,(start,end) in enumerate(zip(starts,starts[1:])):
            i = blocks[j//len(LAGS)]
            lag,((v,base),) = extract(log[start:end],data[10*i:10*i+10])
            assert lag==LAGS[j%len(LAGS)]
            if order==2 and i==2:
                continue
            yield t[0],i,lag,v,base,int(truth[10*i:10*i+2],16)


def report(root,d,original):
    build(d,sweep)
    for seed,i,lag,v,base,actual in records(root,d,original):
        print(seed,i,lag,'agree/pass',grade(v),'correct byte',
              [x[0]==actual for x in v],'leads',[round(x[2],9) for x in v],
              'vs received',[round(x[1]-b,9) for x,b in zip(v,base)],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
