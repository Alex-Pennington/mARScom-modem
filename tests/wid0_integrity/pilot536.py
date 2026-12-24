# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent conditional check of confirmation of an existing refinement.
Four paired synthetic duals, single, null. No extension. Require a new exact
delivery, no lost exact or newly wrong delivery and unchanged controls with
no noise delivery. Keep trigger counts separate from endpoint outcomes.
"""
from pathlib import Path
import subprocess
from trace529 import change
from fades530 import source
from capture530 import capture
from confirm536 import trial, np, ROOT, json, block

WORK = Path('pilot536')


def envelopes():
    WORK.mkdir(mode=0o700,exist_ok=True)
    exe = WORK/'shape'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5350310,1,0.999980);
    emit(5302106,1,1.000020);
    for(int j=5360001;j<=5360384;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        env[int(seed)] = (8*int(size),np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2))
    return env


def cases():
    env = envelopes()
    anchors = [env.pop(s)[2][i] for s,i in ((5350310,5),(5302106,2))]
    for j,(power,sign) in enumerate([(0,-1),(6,1),(0,1),(6,-1)]):
        weight = np.array([1.,10**(power/20)])
        weight /= np.linalg.norm(weight)
        target = anchors[j%2]*weight
        level = np.linalg.norm(target)/np.sqrt(40)
        options = []
        for seed,(bits,pre,blocks) in env.items():
            if seed%2!=int(sign>0) or min(pre*weight)<.30 or max(pre*weight)<.55:
                continue
            rms = np.sqrt(((blocks*weight)**2).sum(2).mean(1))
            for i in range(1,bits//40):
                if min(np.delete(rms,i))<.52:
                    continue
                loss = np.mean((blocks[i]*weight-target)**2)+3*(rms[i]-level)**2
                options.append((loss,seed,i,rms[i]))
        _,ch,i,amp = min(options)
        env.pop(ch)
        low,high = [(450,2550),(300,2700)][j%2]
        print('channel',ch,i,round(level,4),round(amp,4),flush=True)
        yield [ch,-3,75*sign,20*sign,1,power,low,high,'dual','0'],1,5360501+j,5360601+j
    yield [5360385,-3,75,20,1,0,450,2550,'single','0'],1,5360505,5360605
    yield [5360386,-3,-75,-20,1,0,300,2700,'null','0'],1,5360506,5360386


if __name__=='__main__':
    for args in list(cases()):
        s = args[2]
        done = WORK/str(s)
        capture(*args)
        if done.exists():
            print(s,'cached',done.read_text())
            continue
        stock = json.loads((ROOT/str(s)/'receiver').read_text())[4][0]
        disputes = [i for i in range(stock[4]) if len(set(block(s,i)[1]))>1]
        print(s,'emitted disputes',disputes,flush=True)
        result = trial(s)
        with done.open('x') as f:
            json.dump(result,f)
