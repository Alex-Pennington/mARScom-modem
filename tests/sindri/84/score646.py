"""Check capture inventory and summarize frozen sign decisions and local runs."""
import json
from pathlib import Path
import subprocess
import sys

from votes646 import SEEDS, FRAMES, require, digest


def runs(exe, path):
    r=subprocess.run([str(exe),str(path)],text=True,capture_output=True,check=True)
    spans=[]
    for line in r.stdout.splitlines():
        _,i,q=line.rsplit(' ',2)
        i=int(i)
        if float(q)>=0:
            continue
        if spans and i==spans[-1][1]+1:
            spans[-1][1]=i
        else:
            spans.append([i,i])
    return spans


def inspect(out, rows):
    names={'clean','negative','cut','legacy','noise'}|{'f'+str(x) for x in FRAMES}
    keys={(s,n) for s in SEEDS for n in names}
    require(len(rows)==len(keys) and keys=={(x['seed'],x['name']) for x in rows},'inventory')
    require(len({x['pcm'] for x in rows})==len(keys),'duplicate PCM')
    for row in rows:
        s,n=row['seed'],row['name']
        path=out/str(s)/{'clean':'normal','legacy':'unmarked'}.get(n,n)
        audio,=path.glob('audio.*')
        require(digest(audio.read_bytes())==row['pcm'],'PCM identity')
        if n in ('clean','negative'):
            require(all(row[k]['ok'] and row[k]['exact'] and row[k]['seq']
                        for k in ('whole','stream')), 'positive control')
        result={'seed':s,'name':n,'fallback':row['fallback'],'by':row['signs'].get('by'),
                'first':row['blocks'][0][0] if row['blocks'] else None,
                'pre_bad':[b[3] for b in row['blocks'] if b[1] and b[2] and b[5]],
                'pre_extra':[b[3] for b in row['blocks'] if b[1] and b[2] and b[6]]}
        for side,key in [('file','whole'),('stream','stream')]:
            if side not in row['signs']:
                require(row['fallback'],'untraced')
                continue
            _,pairs=row['signs'][side]
            require(len(pairs)==4 and all(x in ('0/4','4/0','0/0') for x in pairs),'votes')
            votes=''.join(v[0] for v in pairs)
            k=sum(x!=votes[0] for x in votes[1:])
            result[side]={**row[key],'votes':votes,'any':k>0,'all':k==3,
                          'ties':pairs.count('0/0'),'opposed':runs(out/'probes',path/('eq.'+side))}
        print(json.dumps(result))


if __name__=='__main__':
    out,path=(Path(x).resolve() for x in sys.argv[1:])
    inspect(out,list(map(json.loads,path.read_text().splitlines())))
