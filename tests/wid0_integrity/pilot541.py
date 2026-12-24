# SPDX-License-Identifier: GPL-3.0-or-later
"""One fixed diagnostic, six fresh dual fades plus single and noise.
Hold out all waveform, receiver and payload evidence during selection.
Require a fresh gain, zero exact losses, new wrongs or worsened blocks,
identical controls, null missing and no marker discrepancies. No extension.
"""
from pathlib import Path
from time import monotonic,process_time
from resource import getrusage,RUSAGE_CHILDREN,RUSAGE_SELF
import json
import subprocess
import numpy as np
from fades530 import source
from trace529 import root,change
from capture530 import capture
from guarded541 import trial,sha256

OUT = Path('pilot541')


def envelopes():
    OUT.mkdir(mode=0o700,exist_ok=True)
    exe = OUT/'envelopes'
    code = change(source.split('int main(){')[0],'void emit(int seed,int order){',
                  'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
    code += '''
int main(){
    emit(5350095,1,1.000020);
    for(int j=5410001;j<=5410256;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
    if not exe.exists():
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*data = line.split()
        v = np.array(data,float).reshape(-1,2)
        yield int(seed),int(size)*8,np.sqrt((v[:54]**2).mean(0)),v[54:].reshape(-1,40,2)


def select():
    options = {-1:[],1:[]}
    singles = []
    for s,bits,pre,blocks in envelopes():
        if s==5350095:
            anchor = blocks[4]
            continue
        levels = np.sqrt((blocks**2).mean((1,2)))
        if s%2:
            singles.append((min(pre[0],np.sqrt((blocks[:,:,0]**2).mean(1)).min()),s))
        if min(pre)<.48:
            continue
        for j in range(1,bits//40-1):
            if np.delete(levels,j).min()<.48:
                continue
            loss = np.mean((blocks[j]-anchor)**2)
            options[1 if s%2 else -1].append((float(loss),s,j))
    used = set()
    for delay,lo,hi in [(1,450,2550),(2,450,2550),(1,300,2350)]:
        for sign in (1,-1):
            loss,s,j = min(v for v in options[sign] if v[1] not in used)
            used.add(s)
            print('channel',s,'target',j,'distance squared',round(loss,5),flush=True)
            yield [s,-3,75*sign,20*sign,delay,0,lo,hi,'dual','0']
    single = max(row for row in singles if row[1] not in used)[1]
    yield [single,-3,75,20,1,0,450,2550,'single','0']
    yield [5410258,-3,-75,-20,1,0,450,2550,'null','0']


def cases():
    for j,t in enumerate(select(),1):
        yield t,1,5410500+j,5410600+j if t[8]!='null' else t[0]


def main():
    wall,cpu = monotonic(),process_time()
    tasks = list(cases())
    assert len(tasks)==len(set(t[0] for t,*_ in tasks))==8
    results = []
    for args in tasks:
        s = args[2]
        capture(*args)
        p = root/str(s)
        digest = sha256((p/'audio').read_bytes()).hexdigest()
        assert digest==(p/'ready').read_text()
        done = OUT/str(s)
        if done.exists():
            key,row = json.loads(done.read_text())
            assert key==digest
        else:
            row = trial(s)
            tmp = done.with_suffix('.tmp')
            tmp.write_text(json.dumps([digest,row]))
            tmp.replace(done)
        results.append(row)
    gain = sum(r[0]!='E' and r[1]=='E' for r in results[:6])
    safe = all((a!='E' or b=='E') and (b!='W' or a=='W') and not worse
               for a,b,_,_,worse,_,_ in results)
    controls = all(r[-1] for r in results[-2:]) and results[-1][:2]==['M','M']
    print('gains',gain,'safe',safe,'controls',controls,'pass',gain>0 and safe and controls)
    child = getrusage(RUSAGE_CHILDREN)
    print('wall, parent and child CPU seconds, peak KiB parent and child',
          monotonic()-wall,process_time()-cpu,child.ru_utime+child.ru_stime,
          getrusage(RUSAGE_SELF).ru_maxrss,child.ru_maxrss)


if __name__=='__main__':
    main()
