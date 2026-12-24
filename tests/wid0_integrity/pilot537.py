# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed two-block fade check. No expansion. Compare stock on identical input.
Require at least one disjoint dual gain, no exact loss, no new wrong, stable
single and null with no null delivery. Reused fade draws are diagnostic only.
"""
from pathlib import Path
import json
import subprocess
import numpy as np
from trace529 import change
from fades530 import source
from capture530 import capture
from guard537 import trial

OUT = Path('pilot537')


def channels():
    OUT.mkdir(mode=0o700,exist_ok=True)
    exe = OUT/'shapes'
    if not exe.exists():
        code = change(source.split('int main(){')[0],
                      'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5310054,1,0.999980);
    for(int j=5370001;j<=5370384;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    options = {-1:[],1:[]}
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        s = int(seed)
        v = np.array(data,float).reshape(-1,2)
        pre = np.sqrt((v[:54]**2).mean(0))
        blocks = v[54:].reshape(-1,40,2)
        if s==5310054:
            anchor = blocks[3:5]
            continue
        if int(size)*8<240 or min(pre)<.45:
            continue
        levels = np.sqrt((blocks**2).mean((1,2)))
        for j in range(3,int(size)*8//40-1):
            if np.delete(levels,[j,j+1]).min()<.50:
                continue
            distance = np.mean((blocks[j:j+2]-anchor)**2)
            options[1 if s%2 else -1].append((float(distance),s,j))
    selected = []
    for sign in (-1,1,-1,1):
        loss,s,j = min(o for o in options[sign] if o[1] not in selected)
        selected.append(s)
        print('selected',s,j,round(loss,5),flush=True)
        yield s,sign,'dual'
    yield 5310054,-1,'dual'
    yield 5310054,-1,'dual'
    yield 5370385,1,'single'
    yield 5370386,-1,'null'


def cases():
    for j,(ch,sign,mode) in enumerate(channels(),1):
        yield [ch,-3,75*sign,20*sign,1,0,450,2550,mode,'0'],1,5370500+j,5370600+j if mode!='null' else ch


if __name__=='__main__':
    for args in list(cases()):
        seed = args[2]
        capture(*args)
        file = OUT/str(seed)
        if file.exists():
            print(seed,'cached',file.read_text(),flush=True)
            continue
        result = trial(seed)
        with file.open('x') as f:
            json.dump(result,f)
