# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate frozen falsification of pending531 only. Four disjoint dual fades,
one single and one null. No extension on inactivity. Exact gain required with
no new wrongs, exact losses, prefix changes, worsened blocks or null delivery."""
from fades530 import source
from native531 import dest
import subprocess
import json
from unittest.mock import patch
from gate530 import root, capture, np, outcome
from native531 import change
import stop531, pending531


def cases():
    exe = dest/'weak'
    if not exe.exists():
        code = source.split('int main(){')[0]
        code = change(code,'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){')
        code = code.replace('1.000020','ratio')
        code += '''
int main(){
    emit(5310171,1,1.000020);
    for(int j=5311001;j<=5311192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        env[int(seed)] = (v[:54],v[54:].reshape(-1,40,2))
    anchor = env.pop(5310171)[1][1]/np.sqrt(2)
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
        yield [ch,-3,75*sign,20*sign,delay,power,low,high,'dual','0'],1,5311201+j,5311301+j
    yield [5311193,-3,75,20,1,0,450,2550,'single','0'],1,5311209,5311309
    yield [5311194,-3,-75,-20,1,0,300,2350,'null','0'],1,5311210,5311194


def test(case):
    capture(*case)
    seed = case[2]
    p = root/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    i = stock[4]
    captured = p/f'stock.{i}'
    # Admission uses receiver fields only, no payload or noise labels.
    eligible = False
    if all(stock[:2]) and not stock[2] and i>0 and captured.exists():
        data = np.fromfile(captured,count=127)
        a,b,_ = data[7:].reshape(3,40)
        eligible = bool(data[1] and data[5]<.25 and (a!=b).any())
    if eligible:
        # Record the rejected block without running post-hoc label diagnostics.
        from trace529 import os,run
        done = stop531.dest/f'{seed}.ok'
        if not done.exists():
            t,order,noise,sha,_ = json.loads((p/'receiver').read_text())
            with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),
                            SHIFT524='0',BANK530=str(stop531.dest/str(seed))):
                digest,(_,_,[out]),_ = run(t,order,p/'audio',True,stop531.dest/'probe')
            assert sha==digest and out[:5]==stock[:5] and out[-1]==stock[-1]
            done.write_text(digest)
        pending531.trial(seed)
    print(seed,t[8],stock[:5],eligible,'stock',outcome(stock,(p/'reference').read_text(),t[8]),flush=True)


if __name__=='__main__':
    for case in cases():
        test(case)
