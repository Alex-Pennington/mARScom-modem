# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze a separate weak-stop challenge. Native nonzero delay only.
Four duals, one single and one null. No extension. Require a new exact
delivery and zero wrongs introduced, exact losses, prefix edits or null
deliveries. Never change a delivered frame or insert a marker."""
from suffix532 import inspect,solve
from fades530 import source
from native531 import dest
import subprocess
import json
from unittest.mock import patch
from gate530 import root, capture, np, outcome
from native531 import change
import stop531, pending531


def cases():
    exe = dest/'weak532'
    if not exe.exists():
        code = source.split('int main(){')[0]
        code = change(code,'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){')
        code = code.replace('1.000020','ratio')
        code += '''
int main(){
    emit(5310054,1,0.999980);
    for(int j=5321001;j<=5321192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        env[int(seed)] = (v[:54],v[54:].reshape(-1,40,2))
    anchor = env.pop(5310054)[1][3]/np.sqrt(2)
    anchor /= np.sqrt(np.mean(np.sum(anchor**2,axis=1)))
    used = set()
    for j,(delay,power,low,high,target) in enumerate([
            (1,0,450,2550,.46),(1,0,450,2550,.46),
            (1,0,450,2550,.42),(1,0,450,2550,.42),
            ]):
        sign = (-1)**j
        a = 10**(power/20)
        weights = np.array([1,a])/np.sqrt(1+a*a)
        options = []
        for channel,(preamble,blocks) in env.items():
            if channel in used or channel%2!=int(sign>0):
                continue
            pre = np.sqrt((preamble**2).mean(0))*weights
            if min(pre)<.24 or np.linalg.norm(pre)<.72:
                continue
            x = blocks*weights
            rms = np.sqrt((x*x).sum(2).mean(1))
            if min(rms[-2:])<.60:
                continue
            for k in range(1,len(rms)-2):
                if min(np.delete(rms,k))>.49:
                    dist = min(np.mean((x[k]-target*r)**2) for r in (anchor,anchor[:,::-1]))
                    options.append((float(dist+2*(rms[k]-target)**2),channel,k,float(rms[k])))
        _,ch,k,rms = min(options)
        used.add(ch)
        print('selected',ch,k,round(rms,5),flush=True)
        yield [ch,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5321201+j,5321301+j
    yield [5321193,-3,75,20,1,0,450,2550,'single','0'],1,5321209,5321309
    yield [5321194,-3,-75,-20,1,0,300,2350,'null','0'],1,5321210,5321194


def decide(seed,stock):
    from trace529 import os,run
    from gate530 import support
    from neighbor530 import folds
    p=root/str(seed)
    i=stock[4]
    if not all(stock[:2]) or stock[2] or not i or not (p/f'stock.{i}').exists():
        return stock,'ineligible'
    v=np.fromfile(p/f'stock.{i}',count=127)
    a,b,_=v[7:].reshape(3,40)
    if not v[1] or v[5]>=.25 or (a==b).all() or stock[3]!=-1 or len(stock[-1])!=10*i:
        return stock,'no native weak stop'
    if min(support(seed)[1])<=0 or min(folds(seed))<=0:
        return stock,'preamble'
    for j in range(i):
        a,b,c=np.fromfile(p/f'stock.{j}',count=127)[7:].reshape(3,40)
        if (a!=b).any() or (b!=c).any():
            return stock,'prefix'
    t,order,noise,sha,_=json.loads((p/'receiver').read_text())
    done=stop531.dest/f'{seed}.ok'
    if not done.exists():
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),
                        SHIFT524='0',BANK530=str(stop531.dest/str(seed))):
            digest,(_,_,[out]),_=run(t,order,p/'audio',True,stop531.dest/'probe')
        assert sha==digest and out[:5]==stock[:5] and out[-1]==stock[-1]
        done.write_text(digest)
    assert done.read_text()==sha
    opt=solve(seed,i)
    if not opt[2] or opt[3]<2:
        return stock,'predictors'
    out,diffs=inspect(seed,{i:opt})
    if not out[2] or out[3]<40*(i+1) or out[3]!=4*len(out[-1]):
        return stock,'parser'
    if diffs:
        return stock,'outside disagreement'
    return out,'accepted'


def trial(seed):
    p=root/str(seed)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    out,reason=decide(seed,stock)
    ref=(p/'reference').read_text()
    print(seed,t[8],reason,stock[:5],outcome(stock,ref,t[8]),outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['check']:
        for seed in [5310204,5320606,5310201,5311209,5320602]:
            trial(seed)
    elif sys.argv[1:]==['fresh']:
        for args in cases():
            capture(*args)
            trial(args[2])
    else:
        raise ValueError(sys.argv[1:])
