# SPDX-License-Identifier: GPL-3.0-or-later
"""Native-delay diagnostic only. No weak stops, alternate marker search,
or existing recovery changes. One gain required, no new wrong, loss,
worse block or control change. Four fresh captures. Never enlarge."""
import sys
from pathlib import Path
import subprocess
from contest533 import vote,block,replay,ROOT,np,json,outcome
from capture530 import capture
from trace529 import change
from fades530 import source


def decide(s,stock):
    if not all(stock[:3]) or stock[3]!=4*len(stock[-1]) or stock[6]:
        return stock,'ineligible'
    changes={}
    checks=[]
    for i in range(1,stock[3]//40-1):
        meta,(a,b,c)=block(s,i)
        if meta[1] and a!=b==c and .25<=meta[5]<.40:
            pick,why=vote(s,i)
            checks.append((i,why))
            if why=='replace':
                changes[i]=pick
    if len(changes)!=1:
        return stock,checks
    return replay(s,stock,changes),checks


def trial(s):
    p=ROOT/str(s)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    out,reason=decide(s,stock)
    ref=(p/'reference').read_text()
    print(s,t[8],reason,stock[:5],out[3],outcome(stock,ref,t[8]),outcome(out,ref,t[8]),flush=True)


def cases():
    folder=Path('native533')
    folder.mkdir(mode=0o700,exist_ok=True)
    exe=folder/'env'
    if not exe.exists():
        code=change(source.split('int main(){')[0],'void emit(int seed,int order){',
                    'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code+='''
int main(){
    emit(5333046,1,.999980);
    emit(5333144,1,.999980);
    for(int j=5334001;j<=5334128;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env={}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data=line.split()
        v=np.array(data,float).reshape(-1,2)/np.sqrt(2)
        env[int(seed)]=(np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2))
    anchors=[env.pop(5333046),env.pop(5333144)]
    for j,(k,lo,hi) in enumerate([(3,450,2550),(6,300,2700)]):
        pre,b=anchors[j]
        sign=(-1)**j
        options=[]
        for s,(p,x) in env.items():
            if s%2!=int(sign>0) or min(p)<.35:
                continue
            for i in range(1,len(x)-3):
                err=np.mean((p-pre)**2)+np.mean((x[i-1:i+2]-b[k-1:k+2])**2)
                options.append((err,s,i))
        _,s,i=min(options)
        print('shape',s,i,flush=True)
        yield [s,-3,75*sign,20*sign,1,0,lo,hi,'dual','0'],1,5334201+j,5334301+j
    yield [5334129,-3,75,20,1,0,450,2550,'single','0'],1,5334203,5334303
    yield [5334130,-3,-75,-20,1,0,300,2700,'null','0'],1,5334204,5334130


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        for seed in [5333202,5333204,5333201,4806902,5270602]:
            trial(seed)
    elif sys.argv[1:]==['fresh']:
        for args in list(cases()):
            capture(*args)
            trial(args[2])
    else:
        raise ValueError(sys.argv[1:])
