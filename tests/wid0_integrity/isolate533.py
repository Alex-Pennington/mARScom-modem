# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Freeze four disjoint 1 ms fades plus single and null.
Only a complete delivered disagreement with two agreeing neighbors, no
native delay, no prior edit, and a unique positive unanimous winner may
change. Require fresh exact gain with zero losses or new wrongs, no worse
word, identical parser and untouched controls. Stop regardless of activity."""
from pathlib import Path
import subprocess
import sys
from trace529 import change
from fades530 import source
from flank533 import choose
from replay533 import ROOT, read, evaluate, block, collect, replay, np, json, outcome
from capture530 import capture


def apply(s,stock):
    if not all(stock[:3]) or stock[3]!=4*len(stock[-1]) or stock[6]:
        return stock,'no unedited delivery'
    count=stock[3]//40
    if count<3:
        return stock,'short'
    indices=[i for i in range(stock[4]) if len(set(block(s,i)[1]))>1]
    if len(indices)!=1 or not 1<=indices[0]<count-1:
        return stock,'no isolated interior disagreement'
    i=indices[0]
    header,(a,b,c)=block(s,i)
    if header[1] or not .25<=header[5]<.32 or b!=c or a==b:
        return stock,'native or quality veto'
    rec=read(s)
    d=evaluate(rec)['blind']['accepted']
    if rec.delay or not d:
        return stock,'lag veto'
    prefix=collect(s,d,stock)
    if not all(Path(f'{prefix}.{k}').exists() for k in [i-1,i,i+1]):
        return stock,'short auxiliary'
    result=choose(s,i)
    if result is None:
        return stock,'filter veto'
    _,words,v,picks=result
    pick=int(picks[0])
    if len(set(picks))!=1 or min(v.max(0))<=0 or min(np.diff(np.sort(v,axis=0)[-2:],axis=0)[0])<=1e-10:
        return stock,'vote veto'
    if pick==c:
        return stock,'confirms stock'
    out=replay(s,stock,{i:pick})
    return out,'changed' if out!=stock else 'parser veto'


def test(s):
    p=ROOT/str(s)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    out,reason=apply(s,stock)
    ref=(p/'reference').read_text()
    print(s,t[8],reason,stock[:5],out[3],outcome(stock,ref,t[8]),outcome(out,ref,t[8]),flush=True)


def cases():
    path=Path('testflank533')
    path.mkdir(mode=0o700,exist_ok=True)
    exe=path/'env'
    if not exe.exists():
        code=change(source.split('int main(){')[0],'void emit(int seed,int order){',
                    'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code+='''
int main(){
    emit(5330117,1,1.000020);
    for(int j=5333001;j<=5333192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env={}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data=line.split()
        v=np.array(data,float).reshape(-1,2)/np.sqrt(2)
        env[int(seed)]=(np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2))
    pre,b=env.pop(5330117)
    for j,(lo,hi) in enumerate([(450,2550),(450,2550),(300,2350),(300,2700)]):
        sign=(-1)**j
        options=[]
        for s,(p,x) in env.items():
            if s%2!=int(sign>0) or max(p)<.6:
                continue
            rms=np.sqrt((x*x).sum(2).mean(1))
            for i in range(1,len(x)-3):
                if min(np.delete(rms,i))<.5:
                    continue
                err=np.mean((p-pre)**2)+np.mean((x[i]-b[3])**2)+.25*np.mean((x[[i-1,i+1]]-b[[2,4]])**2)
                options.append((err,s,i))
        _,s,i=min(options)
        env.pop(s)
        print('shape',s,i,flush=True)
        yield [s,-3,75*sign,20*sign,1,0,lo,hi,'dual','0'],1,5333201+j,5333301+j
    yield [5333193,-3,75,20,1,0,450,2550,'single','0'],1,5333205,5333305
    yield [5333194,-3,-75,-20,1,0,450,2550,'null','0'],1,5333206,5333194


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        for s in [5330301,5320603,4806902,5270602,5311203,5310204,5320602,5320606]:
            test(s)
    elif sys.argv[1:]==['fresh']:
        for args in list(cases()):
            capture(*args)
            test(args[2])
    else:
        raise ValueError(sys.argv[1:])
