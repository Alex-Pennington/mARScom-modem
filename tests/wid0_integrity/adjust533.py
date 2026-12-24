# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze one separate measured-delay diagnostic, limited to weak stops.
Four 2 ms duals, a single and a null. Require an exact gain without
a new wrong, a changed prefix, an exact loss or any null delivery. No extension."""
import sys
import subprocess
from pathlib import Path
from capture530 import capture
from fades530 import source
from trace529 import change
from weak533 import ROOT, json, np, read, evaluate, BANDS, map529, shape, predict
from weak533 import block, metrics, smooth, inspect, outcome

WORK=Path('adjust533')


def decide(seed,stock):
    i=stock[4]
    p=ROOT/str(seed)
    if stock[2] or not all(stock[:2]) or i<1 or stock[3]!=-1 or len(stock[-1])!=10*i:
        return stock,'ineligible'
    if not (p/f'stock.{i}').exists():
        return stock,'no stop'
    meta,base=block(seed,i)
    if not meta[1] or meta[5]>=.25 or base[0]==base[1] or base[1]!=base[2]:
        return stock,'no measured weak disagreement'
    if any(len(set(block(seed,j)[1]))!=1 for j in range(i)):
        return stock,'prefix veto'
    rec=read(seed)
    fit=evaluate(rec)['blind']
    lag=fit['accepted']
    bands={r[1] for r in fit['choices']}
    if not lag or len(bands)!=1 or 0 in bands or abs(lag-rec.delay)!=1:
        return stock,'spacing veto'
    z=map529.grid(seed,'stock',i)
    assert z.lag==rec.delay
    matched=shape(z,BANDS[bands.pop()],rec.frequency,lag)
    plain=shape(z,None,0,lag)
    wins,ok,rows,_=predict(matched,matched,base)
    if not ok:
        return stock,'filtered vote'
    pick=wins[0]
    _,_,other,_=predict(plain,matched,base)
    pool=set(base)|{w for _,a,b in rows+other for w in (a,b)}
    def value(w):
        return np.r_[metrics(matched,w)[3:]+1,smooth(matched,w)]
    margin=value(pick)-np.stack([value(w) for w in pool-{pick}]).max(0)
    if min(margin)<=1e-10:
        return stock,'union veto'
    out,diffs=inspect(seed,{i:(base[2],pick,ok,3)})
    if diffs or not out[2] or out[3]<40*(i+1) or out[3]!=4*len(out[-1]):
        return stock,'parser or neighbor veto'
    return out,f'{rec.delay} to {lag}'


def trial(seed):
    p=ROOT/str(seed)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    out,reason=decide(seed,stock)
    ref=(p/'reference').read_text()
    print(seed,t[8],reason,stock[:5],out[3],outcome(stock,ref,t[8]),outcome(out,ref,t[8]),flush=True)


def cases():
    WORK.mkdir(exist_ok=True,mode=0o700)
    exe=WORK/'shapes'
    if not exe.exists():
        code=change(source.split('int main(){')[0],'void emit(int seed,int order){',
                    'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code+='''
int main(){
    emit(5330255,1,1.000020);
    for(int j=5331001;j<=5331192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    shapes={}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data=line.split()
        x=np.array(data,float).reshape(-1,2)/np.sqrt(2)
        shapes[int(seed)]=(x[:54],x[54:].reshape(-1,40,2))
    anchor=shapes.pop(5330255)[1][2]
    target=anchor/np.sqrt(np.mean(np.sum(anchor**2,axis=1)))
    for j,(low,high,level) in enumerate([(450,2550,.41),(450,2550,.41),
                                         (300,2350,.44),(300,2700,.44)]):
        sign=(-1)**j
        options=[]
        for seed,(p,b) in shapes.items():
            pre=np.sqrt(np.mean(p*p,0))
            if seed%2!=int(sign>0) or min(pre)<.38 or np.linalg.norm(pre)<.8:
                continue
            rms=np.sqrt(np.mean(np.sum(b*b,2),1))
            for i in range(1,len(b)-2):
                if min(np.delete(rms,i))<.53:
                    continue
                err=min(np.mean((b[i]-level*r)**2) for r in (target,target[:,::-1]))
                options.append((err+3*(rms[i]-level)**2,seed,i))
        _,seed,i=min(options)
        shapes.pop(seed)
        print('shape',seed,i,flush=True)
        yield [seed,-3,75*sign,20*sign,2,0,low,high,'dual','0'],1,5331201+j,5331301+j
    yield [5331193,-3,75,20,2,0,450,2550,'single','0'],1,5331205,5331305
    yield [5331194,-3,-75,-20,2,0,450,2550,'null','0'],1,5331206,5331194


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        for seed in [5330305,5330304,5310204,5320606,5320602,4806902,5270602]:
            trial(seed)
    elif sys.argv[1:]==['fresh']:
        for args in list(cases()):
            capture(*args)
            trial(args[2])
    else:
        raise ValueError(sys.argv[1:])
