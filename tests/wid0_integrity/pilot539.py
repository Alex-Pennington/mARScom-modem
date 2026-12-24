# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded mechanism check. Four fresh dual fades, two reused-channel
draws, one single fade and one null. No extension. Require a fresh dual
exact gain, no new wrong, no exact loss or worsened block, stable controls
and no null delivery. Archive cases and reused channels cannot pass it.
"""
from pathlib import Path
import subprocess
from trace529 import change
from fades530 import source
from capture530 import capture
from compact539 import ROOT, json, np, trial

OUT = Path('pilot539')


def select():
    OUT.mkdir(mode=0o700,exist_ok=True)
    exe = OUT/'envelopes'
    if not exe.exists():
        code = change(source.split('int main(){')[0],'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5350095,1,1.000020);
    for(int j=5390001;j<=5390256;j++)emit(j,1,(j%2)?1.000020:0.999980);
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
        if s==5350095:
            anchor = blocks[4:6]
            continue
        if min(pre)<.45:
            continue
        levels = np.sqrt((blocks**2).mean((1,2)))
        for j in range(1,int(size)*8//40-2):
            if np.delete(levels,[j,j+1]).min()<.52:
                continue
            loss = np.mean((blocks[j:j+2]-anchor)**2)
            options[1 if s%2 else -1].append((float(loss),s,j))
    selected = []
    for sign in (1,-1,1,-1):
        loss,s,j = min(v for v in options[sign] if v[1] not in selected)
        selected.append(s)
        print('channel',s,'block',j,'loss',round(loss,5),flush=True)
        yield s,sign,'dual'
    yield 5350095,1,'dual'
    yield 5350095,1,'dual'
    yield 5390257,1,'single'
    yield 5390258,-1,'null'


def cases():
    for j,(s,sign,mode) in enumerate(select(),1):
        yield [s,-3,75*sign,20*sign,1,0,450,2550,mode,'0'],1,5390500+j,5390600+j if mode!='null' else s


def main():
    results = []
    for args in list(cases()):
        s = args[2]
        capture(*args)
        p = ROOT/str(s)
        done = OUT/str(s)
        if done.exists():
            digest,row = json.loads(done.read_text())
            assert digest==(p/'ready').read_text()
        else:
            row = trial(s)
            temp = done.with_suffix('.tmp')
            temp.write_text(json.dumps([(p/'ready').read_text(),row]))
            temp.replace(done)
        results.append(row)
    safe = all((a!='E' or b=='E') and (a=='W' or b!='W') and not damage
               for a,b,_,_,damage,_,_ in results)
    controls = all(r[-1] for r in results[-2:]) and results[-1][:2]==['M','M']
    gain = sum(r[0]!='E' and r[1]=='E' for r in results[:4])
    print('fresh gains',gain,'safe',safe,'controls',controls,'pass',bool(gain and safe and controls))


if __name__=='__main__':
    main()
