# SPDX-License-Identifier: GPL-3.0-or-later
"""Check exact pre-recovery agreement on proposal-bearing archived bursts."""
from timing_probe import selected, fixture, sub
from pathlib import Path
import json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

root=Path('pass-build')
def build():
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'const std::vector<int>& original, int increment)',
          'const std::vector<int>& original, int increment,const std::vector<int>& firstpass)')
    s=sub(s,'code, refined, ip->increment);','code, refined, ip->increment,v);')
    s=sub(s,'if(cv<=0){',r'''std::fprintf(stderr,"P %ld %llu %llu %llu %d\n",
                (block-in.start_sym)/(channels*kWalshLen),(unsigned long long)pack(firstpass),
                (unsigned long long)initial,(unsigned long long)best.second,int(cv<=0));
            if(cv<=0){''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ipass-build',
                    '-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def run(task):
    t,meta,got=task
    r=subprocess.run([str(root/'check'),str(t[0]),'short',*map(str,t[1:]),'1'],
                     capture_output=True,text=True,check=True,timeout=180)
    truth,line=r.stdout.splitlines()
    f=line.split(' ')
    assert truth==fixture(t[0]) and list(map(int,f[1:9]))==meta
    assert got is None or f[-1]==got
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    rows=[]
    for l in r.stderr.splitlines():
        if not l.startswith('P '):continue
        i,u,v,w,blocked=map(int,l.split()[1:])
        assert t[8]!='null' and 0<=i<len(bits)//40
        ref=sum(int(bits[40*i+(j+6)%40])<<j for j in range(40))
        rows.append([t[0],i,(u^v).bit_count(),*( (x^ref).bit_count() for x in (u,v,w)),blocked])
    assert len(rows)==meta[6] and sum(x[-1] for x in rows)==meta[7]
    return rows

if __name__=='__main__':
    if not root.exists():build()
    with ThreadPoolExecutor(5) as pool:
        for rows in pool.map(run,selected(int(sys.argv[1]))):
            for row in rows:print(json.dumps(row),flush=True)
