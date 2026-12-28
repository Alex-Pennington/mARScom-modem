"""Reproduce the selected baseline failure and the limits of the sign screen."""
import json
from pathlib import Path
import subprocess
import sys

from votes646 import SEEDS, require
from score646 import inspect


def check(out, rows):
    # inspect validates the complete case inventory before emitting records.
    from contextlib import redirect_stdout
    from io import StringIO
    buf=StringIO()
    with redirect_stdout(buf):
        inspect(out,rows)
    reports=list(map(json.loads,buf.getvalue().splitlines()))
    paths=[]
    for row,x in zip(rows,reports):
        n=x['name']
        paths.append(out/str(x['seed'])/{'clean':'normal','legacy':'unmarked'}.get(n,n))
        require(not x['fallback'] and row['same'] and row['whole']==row['stream'],'API agreement')
        require(x['by']<x['first'] and row['signs']['stream'][0]==11520,'chronology')
        expected={'f0.5':'4000','f2':'4000','f10':'0400','f26':'0004'}.get(n,'0000')
        for side in ('file','stream'):
            y=x[side]
            require(y['ok'] and not y['ties'] and y['votes']==expected,'signs')
            if n in ('f0.5','f2'):
                require(not y['seq'] and y['length']==270 and y['errors']==1599,'inversion')
                require(x['pre_bad']==[0,90] and y['all'],'early errors')
            elif n in ('cut','legacy'):
                require(not y['seq'] and not y['errors'] and y['length']==180,'extent')
                require(y['padded']==(n=='legacy'),'padding')
            else:
                require(y['exact'] and y['seq'],'control')
    r=subprocess.run([str(out/'prefix'),*map(str,paths)],text=True,capture_output=True,check=True)
    observed={}
    transient={}
    for line in r.stdout.splitlines():
        if not line.rsplit(' ',5)[0].endswith('/'):
            name,*v=line.rsplit(' ',11)
            observed[Path(name)]=v
        else:
            name,end,votes,total,a,b=line.rsplit(' ',5)
            transient[Path(name),end]=(votes,total,a,b)
    require(set(observed)==set(paths),'prefix coverage')
    for d,x in zip(paths,reports):
        total,a,b,snr,neg,u,v,votes,opposite,changed,other=observed[d]
        require(total=='686' and votes==x['stream']['votes']+'0000','later evidence')
        require(opposite==votes.translate(str.maketrans('04','40')),'sign reversal')
        require((a,b)==('685','0') if x['stream']['all'] else a=='0' and int(b)>=685,
                'first block')
        require(float(snr)>0>float(neg) and int(changed)==int(x['stream']['all']),'weight control')
    require(len(transient)==4,'transient count')
    for seed in SEEDS:
        p=out/str(seed)/'normal'
        require(transient[p,'29']==('40004444','686','0','685'),'temporary')
        require(transient[p,'288']==('40000000','686','685','0'),'sustained')
    print('22 pairs verified, 4 inverted, 4 exact isolated disagreements, 2 transient pairs')


if __name__=='__main__':
    out,path=(Path(x).resolve() for x in sys.argv[1:])
    check(out,list(map(json.loads,path.read_text().splitlines())))
