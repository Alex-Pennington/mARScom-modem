# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Compare stock, relaxed refined search and stock endpoint lock.
Seed 4750003 tests corruption of the marker. 4730005 tests earlier payload repair.
Disjoint 4760001..12 groups. Reject any exact loss, newly wrong or null accept.
Zero fresh gains is inconclusive. No deployment or threshold tuning."""
from pathlib import Path
import shutil, subprocess,json
from concurrent.futures import ThreadPoolExecutor
from predictive_panel import sub
from pool_worker import score
from payload_audit import fixture

def build(root):
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline std::vector<int> walsh_recover(','''inline thread_local bool extra=false;
inline std::vector<int> walsh_recover(''')
    s=sub(s,'if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',
          '''extra=use_predict && !alt_wins;
        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && (alt_wins || extra)) {''')
    s=sub(s,'// Seed the candidate list with the original observations.',
          'if(!extra){')
    s=sub(s,'if (!recovery_delay_measured) {','} if (!recovery_delay_measured) {')
    s=sub(s,'if(use_predict){','if(false){')
    s=sub(s,'    if(best.second!=initial){',r'''    if(extra){
        double floor=score(initial);
        best={predict(initial),initial};
        for(auto item:ranked)if(item.first>floor){
            double p=predict(item.second);
            if(p>best.first)best={p,item.second};
        }
        std::fprintf(stderr,"extra %d\n",int(best.second!=initial));
    }
    if(best.second!=initial){''')
    s=sub(s,'    if(best.second!=initial){',r'''    if(extra && best.second!=initial){
        std::fprintf(stderr,"delta %ld %.9f %.9f\n",long((block-in.start_sym)/(channels*kWalshLen)),
            score(best.second)-score(initial),predict(best.second)-predict(initial));
    }
    if(best.second!=initial){''')
    s=sub(s,'    long nb = r.eom ?',r'''    std::fprintf(stderr,"stream%d ",int(use_predict));
    for(int x: outbits)std::fputc('0'+x,stderr);
    std::fputc('\n',stderr);
    long nb = r.eom ?''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'test')],check=True)


MARK=f'{0x4B65A5B2:032b}'

def trial(t):
    p=subprocess.run(['span476/test',str(t[0]),'short',*map(str,t[1:])],
                     capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for x in sorted(lines):
        *f,data=x.split(' ')
        arms.append([*map(int,f[1:]),data])
    result=score([t,ref,arms])
    logs=p.stderr.splitlines()
    changes=[x for x in logs if x.startswith('delta ')]
    a,r=arms
    assert len(changes)==logs.count('extra 1')
    info=dict(seed=t[0],mode=t[8],snr=t[1],out=result,search=logs.count('extra 0')+len(changes),
              changes=changes,bytes_changed=a[-1]!=r[-1],cpu=[x[8] for x in arms],
              end=[x[3] if x[2] else -1 for x in arms])
    if t[0] in (4750003,4730005):
        streams=[]
        for i,x in enumerate(arms):
            raw,=[l[8:] for l in logs if l.startswith('stream%d '%i)]
            end=raw.find(MARK)
            assert end==info['end'][i] and len(raw)==40*x[4]
            bits=raw if end<0 else raw[:end]
            assert bits==''.join(f'{b:08b}' for b in bytes.fromhex(x[-1]))
            streams.append(raw)
        old,new=streams
        n=len(ref)*4
        assert len(old)==len(new) and old.find(MARK)==n
        diff=[j for j,(u,v) in enumerate(zip(old,new)) if u!=v]
        info.update(blocks=sorted(set(j//40 for j in diff)),payload=sum(j<n for j in diff),
                    marker=sum(n<=j<n+32 for j in diff),tail=sum(j>=n+32 for j in diff),
                    restore_marker=(new[:n]+MARK+new[n+32:]).find(MARK),
                    restore_payload=(old[:n]+new[n:]).find(MARK))
        assert info['blocks']==sorted(int(x.split()[1]) for x in changes)
        assert result==('EME' if t[0]==4750003 else 'WEE')
    return info

def development():
    for seed,k,d,p in [(4750003,1,.5,-6),(4730005,1,1,6)]:
        # 4750003 used j=2 and positive offsets.
        print(json.dumps(trial([seed,-3,75*k,20*k,d,p,300,2700,'dual','01'])),flush=True)

def fresh():
    rows=[[4760001+j,n,k*75,k*20,[.5,1,2][j%3],[-6,6,0][j%3],
           300,2700,m,'01' if j%4 in (0,3) else '10']
          for j in range(12) for k in [(-1)**j]
          for m,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]]
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(trial,rows):print(json.dumps(r),flush=True)

if __name__=='__main__':
    build(Path('span476'))
    development()
    fresh()
