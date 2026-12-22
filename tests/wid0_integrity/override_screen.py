# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze four screens. Need two independent exact gains, no exact loss,
no new wrong, no null accept. Subsequent replication required."""
import delay_trace as d
from override_trace import *
rule=r'''
    int flags=0;
    if(best.second!=initial){
        if(margin<0.01) flags|=1;
        if(cv<=0) flags|=2;
        if(flags) flags|=4;
        if(triple && flags) flags|=8;
    }
    std::fprintf(stderr,"OT %ld %llu %llu %d %.10f %.10f %d\n",
        (block-in.start_sym)/(channels*kWalshLen),(unsigned long long)initial,
        (unsigned long long)best.second,triple,margin,cv,flags);
    if(flags & override_arm)return original;
'''
def build():
    d.build(False)
    root=Path('delay-test')
    h=root/'m110d/appd_walsh.h'
    h.write_text(sub(h.read_text(),'inline std::vector<int> walsh_recover(', 'inline int override_arm=0;\ninline std::vector<int> walsh_recover('))
    h=root/'m110d/appd_rx.h'
    h.write_text(sub(h.read_text(),'int calls=0;', 'override_arm=selected; int calls=0;'))
    inject(root,rule)
def trial(job):
    t,m=job
    stock,log=d.run(t,m,'0',False)
    events=[]
    flags=0
    for line in log.splitlines():
        if not line.startswith('OT '):continue
        _,i,a,b,tr,margin,cv,mask=line.split()
        flags|=int(mask)
        events.append([int(i),int(a),int(b),int(tr),float(margin),float(cv),int(mask)])
    # Decisions cannot diverge before a flagged change. Rerun every affected rule.
    arms=''.join(str(i) for i in (1,2,4,8) if flags&i)
    changed=iter(d.run(t,m,arms,False)[0] if arms else [])
    result=stock+[next(changed) if flags&i else stock[0] for i in (1,2,4,8)]
    if flags:assert d.run(t,m,'84210',False)[0]==result[::-1]
    return t,m,result,events
def panel(base):
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('ov%d.jsonl'%base,'x') as f:
        for n,m,snr in [(96,'dual',-3),(32,'dual',8),(24,'single',-3),(16,'null',-3)]:
            jobs=[((base+i,snr,k*75,k*20),m) for i in range(1,n+1) for k in ([1] if m=='null' else [1,-1])]
            counts=Counter()
            for row in pool.map(trial,jobs):
                print(json.dumps(row),file=f,flush=True)
                counts[''.join(x[0] for x in row[2])]+=1
            print(m,snr,counts,flush=True)
if __name__=='__main__':
    build()
    for t in [(4660100,8,-75,-20),(4620028,-3,-75,-20),(4640003,-3,-75,-20),(4640026,-3,-75,-20)]:
        print(t,[x[0] for x in trial((t,'dual'))[2]],flush=True)
    panel(4680000)
