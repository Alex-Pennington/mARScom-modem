# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint stop-only check. Four duals and two controls, one look.
Require fresh M to E, no new wrong or loss, unchanged controls and null M.
Close the check without expansion if coverage or efficacy is insufficient.
"""
from pilot541 import (Path,np,json,root,source,change,subprocess,capture,sha256,
                      getrusage,RUSAGE_SELF,RUSAGE_CHILDREN,monotonic,process_time)
from stop541 import trial

OUT = Path('holdout541')


def cases():
    OUT.mkdir(mode=0o700,exist_ok=True)
    exe = OUT/'envelopes'
    if not exe.exists():
        code = change(source.split('int main(){')[0],'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5410085,1,1.000020);
    for(int j=5411001;j<=5411192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    options = {1:[],-1:[]}
    singles = []
    for line in subprocess.check_output([exe],text=True).splitlines():
        seed,size,*values = line.split()
        s = int(seed)
        v = np.array(values,float).reshape(-1,2)
        pre = np.sqrt((v[:54]**2).mean(0))
        blocks = v[54:].reshape(-1,40,2)
        if s==5410085:
            anchor = blocks[3]
            continue
        if s%2:
            singles.append((min(pre[0],np.sqrt((blocks[:,:,0]**2).mean(1)).min()),s))
        if min(pre)<.50:
            continue
        levels = np.sqrt((blocks**2).mean((1,2)))
        for j in range(3,int(size)*8//40-1):
            if np.delete(levels,j).min()<.55:
                continue
            distance = np.mean((blocks[j]-anchor)**2)
            options[1 if s%2 else -1].append((float(distance),s,j))
    used = set()
    for k,sign in enumerate((1,-1,1,-1),1):
        dist,s,j = min(v for v in options[sign] if v[1] not in used)
        used.add(s)
        print('channel',s,'target',j,'distance squared',round(dist,5),flush=True)
        yield [s,-3,75*sign,20*sign,2,0,450,2550,'dual','0'],1,5411500+k,5411600+k
    single = max(v for v in singles if v[1] not in used)[1]
    yield [single,-3,75,20,2,0,450,2550,'single','0'],1,5411505,5411605
    yield [5411194,-3,-75,-20,2,0,450,2550,'null','0'],1,5411506,5411194


def main():
    wall,cpu = monotonic(),process_time()
    results = []
    for args in list(cases()):
        s = args[2]
        capture(*args)
        digest = sha256((root/str(s)/'audio').read_bytes()).hexdigest()
        file = OUT/str(s)
        if file.exists():
            key,row = json.loads(file.read_text())
            assert key==digest
        else:
            row = trial(s)
            tmp = file.with_suffix('.tmp')
            tmp.write_text(json.dumps([digest,row]))
            tmp.replace(file)
        results.append(row)
    gains = sum(r[:2]==['M','E'] for r in results[:4])
    safe = all(r[-1] or r[:2]==['M','E'] for r in results)
    controls = all(r[-1] for r in results[-2:]) and results[-1][:2]==['M','M']
    print('gains',gains,'safe',safe,'controls',controls,'pass',gains>0 and safe and controls)
    child = getrusage(RUSAGE_CHILDREN)
    print('wall, parent and child CPU seconds, peak KiB parent and child',
          monotonic()-wall,process_time()-cpu,child.ru_utime+child.ru_stime,
          getrusage(RUSAGE_SELF).ru_maxrss,child.ru_maxrss)


if __name__=='__main__':
    main()
