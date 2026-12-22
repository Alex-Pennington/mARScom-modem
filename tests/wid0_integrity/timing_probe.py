# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline proposal diagnostics, no changes to stock or P decisions."""
import concurrent.futures, json, shutil, subprocess, sys
from pathlib import Path
from hashlib import sha256
from predictive_panel import sub
from payload_audit import fixture

out = Path('timing-check')
five = {4700182,4700202,4700784,4700985,4701030}

def build():
    shutil.copytree('predictive', out)
    h = out/'m110d/appd_walsh.h'
    s = sub(h.read_text(),'auto predict=[&](uint64_t word){',
            'auto predict=[&](uint64_t word,int j,int radius){')
    for old,new in [('received[timing_radius]','received[j]'),('energy[timing_radius]','energy[j]'),
                    ('lo-2*width','lo-radius*width'),('hi+2*width','hi+radius*width')]:
        s = sub(s,old,new)
    s = sub(s,'double cv=predict(best.second)-predict(initial);',r'''
            double cv=predict(best.second,timing_radius,2)-predict(initial,timing_radius,2);
            std::fprintf(stderr,"A %ld %d %llu %llu %.12g",
                (block-in.start_sym)/(channels*kWalshLen),delay,
                (unsigned long long)initial,(unsigned long long)best.second,best.first-score(initial));
            for(int r : {2,1,4}){
                double u=-1e99,v=-1e99;
                for(int j=0;j<alignments;j++){
                    double x=predict(initial,j,r),z=predict(best.second,j,r);
                    u=std::max(u,x);v=std::max(v,z);
                    std::fprintf(stderr," %.12g",z-x);
                }
                std::fprintf(stderr," %.12g",v-u);
            }
            std::fprintf(stderr,"\n");''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Itiming-check',
                    '-DM110D_WALSH_FING_THR=2.0',str(out/'bench.cpp'),'-o',str(out/'check')],check=True)

def selected(panel):
    path = Path('predictive.jsonl' if panel==470 else 'eom471.jsonl')
    expected = {470:'25d3abc9c0ae68b3662afe676fa0ec06e45f09b7a07f2b23eecb8dd8b7100487',
                471:'038655e822ba8000d1b73337a33398240349c8f19291acacc6e63017b6a4ff61'}
    if sha256(path.read_bytes()).hexdigest()!=expected[panel]:
        raise ValueError('archive hash')
    for record in map(json.loads,path.read_text().splitlines()):
        if panel==470:
            t,(_,p)=record
            t,meta,got=t[:-1],p[1:9],p[-1]
        else:
            t,_,_,_,meta,_=record
            got=None
        if meta[6]:
            yield t,meta,got

def run(task):
    t,meta,got=task
    proc=subprocess.run([str(out/'check'),str(t[0]),'short',*map(str,t[1:]),'1'],
                        capture_output=True,text=True,check=True,timeout=180)
    truth,line=proc.stdout.splitlines()
    fields=line.split(' ')
    assert truth==fixture(t[0]) and list(map(int,fields[1:9]))==meta
    assert got is None or fields[-1]==got
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    events=[]
    for line in proc.stderr.splitlines():
        if not line.startswith('A '):continue
        _,i,d,u,v,*scores=line.split()
        i=int(i)
        assert len(scores)==13
        a=b=None
        if t[8]!='null' and 0<=i<len(bits)//40:
            ref=sum(int(bits[40*i+(j+6)%40])<<j for j in range(40))
            a,b=[(int(w)^ref).bit_count() for w in (u,v)]
        events.append([t[0],t[8],i,int(d),a,b,*map(float,scores)])
    assert len(events)==meta[6] and sum(e[8]<=0 for e in events)==meta[7]
    return events

if __name__=='__main__':
    panel=int(sys.argv[1])
    if not out.exists():build()
    tasks=sorted(selected(panel),key=lambda x:x[0][0] not in five)
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for rows in pool.map(run,tasks):
            for row in rows:print(json.dumps(row),flush=True)
