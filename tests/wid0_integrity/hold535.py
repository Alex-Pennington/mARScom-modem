# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze four dual-path fades, one single path and a noise control.
Conditional diagnostic at -3 dB only. No extension or retuning.
Require at least one new exact, no exact loss, no new wrong, no changes
to either control and no null delivery. Keep all production decisions.
"""
from pathlib import Path
import subprocess
from trace529 import change
from fades530 import source
from capture530 import capture
from mix535 import np, trial, ROOT, json, block

WORK = Path('hold535')


def cases():
    WORK.mkdir(mode=0o700,exist_ok=True)
    exe = WORK/'shapes'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5301117,1,1.000020);
    emit(5330255,1,1.000020);
    for(int j=5350001;j<=5350384;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)/np.sqrt(2)
        env[int(seed)] = (np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2))
    targets = [env.pop(s)[1][2] for s in (5301117,5330255)]
    for j,(delay,sign) in enumerate([(1,1),(2,-1),(1,-1),(2,1)]):
        target = targets[delay-1]
        level = np.linalg.norm(target)/np.sqrt(40)
        options = []
        for seed,(pre,blocks) in env.items():
            if seed%2!=int(sign>0) or min(pre)<.32 or max(pre)<.56:
                continue
            rms = np.sqrt((blocks**2).sum(2).mean(1))
            for i in range(1,len(blocks)-2):
                if min(np.delete(rms,i))<.48:
                    continue
                loss = min(np.mean((blocks[i]-t)**2) for t in (target,target[:,::-1]))
                options.append((loss+3*(rms[i]-level)**2,seed,i,rms[i]))
        _,s,i,rms = min(options)
        env.pop(s)
        print('channel',s,i,round(level,4),round(rms,4),flush=True)
        yield [s,-3,75*sign,20*sign,delay,0,450,2550,'dual','0'],1,5350501+j,5350601+j
    yield [5350385,-3,75,20,1,0,450,2550,'single','0'],1,5350505,5350605
    yield [5350386,-3,-75,-20,1,0,450,2550,'null','0'],1,5350506,5350386


if __name__=='__main__':
    for args in list(cases()):
        seed = args[2]
        p = ROOT/str(seed)
        done = WORK/str(seed)
        if done.exists():
            assert json.loads((p/'receiver').read_text())[:3]==[args[0],args[1],args[3]]
            print(seed,'cached',done.read_text())
            continue
        capture(*args)
        result = trial(seed)
        with done.open('x') as f:
            json.dump(result,f)
