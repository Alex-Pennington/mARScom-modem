# SPDX-License-Identifier: GPL-3.0-or-later
"""Prospective test of the adjacent-pair rule, separate from hold535.
Select four channels by a two-block envelope before decoding. Add single
and null. No extensions. Require a fresh exact gain and zero new wrong,
exact loss, worsened block, control change or delivery from noise.
"""
from pathlib import Path
from capture530 import capture
from hold535 import change, source, subprocess, np, ROOT, json
from pair535 import trial

WORK = Path('double535')


def cases():
    WORK.mkdir(mode=0o700,exist_ok=True)
    exe = WORK/'shapes'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5350095,1,1.000020);
    for(int j=5351001;j<=5351384;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)/np.sqrt(2)
        env[int(seed)] = (int(size)*8,np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2))
    target = env.pop(5350095)[2][4:6]
    for j,sign in enumerate([1,-1,1,-1]):
        options = []
        for seed,(bits,pre,blocks) in env.items():
            if seed%2!=int(sign>0) or min(pre)<.32 or max(pre)<.56:
                continue
            rms = np.sqrt((blocks**2).sum(2).mean(1))
            for i in range(1,bits//40-2):
                if min(np.delete(rms,[i,i+1]))<.5:
                    continue
                cost = min(np.mean((blocks[i:i+2]-t)**2) for t in (target,target[:,:,::-1]))
                options.append((cost,seed,i))
        _,s,i = min(options)
        env.pop(s)
        print('channel',s,i,flush=True)
        yield [s,-3,75*sign,20*sign,1,0,450,2550,'dual','0'],1,5351501+j,5351601+j
    yield [5351385,-3,75,20,1,0,450,2550,'single','0'],1,5351505,5351605
    yield [5351386,-3,-75,-20,1,0,450,2550,'null','0'],1,5351506,5351386


if __name__=='__main__':
    for args in list(cases()):
        seed = args[2]
        done = WORK/str(seed)
        capture(*args)
        if not done.exists():
            result = trial(seed)
            with done.open('x') as f:
                json.dump(result,f)
        else:
            print(seed,'cached',done.read_text())
