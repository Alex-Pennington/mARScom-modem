#!/usr/bin/env python3
"""Build disposable native #85 probe comparator, observe selected untruncated hard bits,
check all outputs trace-off/on and exact pairing. No receiver or channel policy changed.
All logs and build products must live outside Git."""
import argparse
import hashlib
import pathlib
import subprocess
import os
import shutil
import re
import json
import sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
def replace_once(src, old, new):
    assert src.count(old)==1, old
    return src.replace(old,new)
def build(work):
    src=work/'src'
    shutil.copytree(ROOT/'third_party/m110b-appc/src',src)
    patch=(HERE/'current.patch').read_text().replace('a/third_party/m110b-appc/src/','a/').replace('b/third_party/m110b-appc/src/','b/')
    subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=src,input=patch,text=True,check=True)
    path=src/'appc_rx.cpp'
    original=path.read_text()
    # Exactly the final selected native A/B information word, before truncation.
    # The probe-only retry can be discarded after gating: tag every attempted report.
    traced=replace_once(original,'    if (eom_at >= 0) all_bits.resize(size_t(eom_at));', '''    if (std::getenv("SINDRI_NEAR628")) {
      std::fprintf(stderr,"PRE start=%ld mode=%s B=%d marker=%ld assisted=%d raw=",bu.start_sample,mode_name(m).c_str(),bu.second_pass,eom_at,assisted);
      for (auto b : all_bits) std::fputc('0'+b,stderr);
      std::fputc('\\n',stderr);
    }
    if (eom_at >= 0) all_bits.resize(size_t(eom_at));''')
    traced=replace_once(traced,'    if (assisted && !bu.clean) continue;', '''    if (std::getenv("SINDRI_NEAR628"))
      std::fprintf(stderr,"DISPOSITION start=%ld emit=%d clean=%d\\n",bu.start_sample,!assisted||bu.clean,bu.clean);
    if (assisted && !bu.clean) continue;''')
    path.write_text(traced)
    # Fingerprint actual draw order, without re-evaluating either Gaussian on a
    # fading path. Keep the legacy native evaluation order (R14) as observed here.
    path=src/'channel.cpp'
    channel=path.read_text()
    channel=replace_once(channel,'#include <cmath>','#include <cmath>\n#include <cstdlib>\n#include <cstdio>\n#include <cstring>')
    channel=replace_once(channel,'  if (c.fading) {','''  const bool trace = std::getenv("SINDRI_NEAR628") != nullptr;
  uint64_t fading_hash = 14695981039346656037ull, noise_hash = fading_hash;
  auto add=[](uint64_t& h,double v){uint64_t q; std::memcpy(&q,&v,8);h^=q;h*=1099511628211ull;};
  if (c.fading) {''')
    channel=replace_once(channel,'    double dly = c.delay_ms','''    if (trace) for (size_t i=0;i<n;++i) {
      add(fading_hash,g1[i].real());add(fading_hash,g1[i].imag());
      add(fading_hash,g2[i].real());add(fading_hash,g2[i].imag());
    }
    double dly = c.delay_ms''')
    channel=replace_once(channel,'  for (auto& v : pb) v += sn * rng.gauss();','''  for (auto& v : pb) {
    double draw=rng.gauss();
    if(trace) add(noise_hash,draw);
    v += sn * draw;
  }
  if (trace) std::fprintf(stderr,"DRAW fading=%016llx noise=%016llx scale=%.17g n=%zu\\n",
    (unsigned long long)fading_hash,(unsigned long long)noise_hash,sn,n);''')
    path.write_text(channel)
    cmd=['g++','-std=c++17','-O3','-pthread','-I'+str(src),'-I'+str(ROOT/'third_party/m110-modem/src'),*map(str,sorted(src.glob('*.cpp'))),str(HERE/'near628.cpp'),'-o',str(work/'native')]
    subprocess.run(cmd,check=True)
def run(work,selection):
    base=os.environ.copy();base.pop('SINDRI_NEAR628',None)
    for tag in ('off','on'):
        env=base.copy()
        if tag=='on':env['SINDRI_NEAR628']='1'
        with (work/f'{selection}-{tag}.out').open('w') as stdout,(work/f'{selection}-{tag}.err').open('w') as stderr:
            subprocess.run([str(work/'native'),selection],stdout=stdout,stderr=stderr,env=env,check=True)
    a=(work/f'{selection}-off.out').read_bytes()
    b=(work/f'{selection}-on.out').read_bytes()
    assert a==b, 'native report identity mismatch'
    return hashlib.sha256(a).hexdigest()
def kv(s):
    return dict(re.findall(r'(\w+)=([^ ]*)',s.strip()))
MARKER=f'{0x4B65A5B2:032b}'
def markers(s):
    return [i for i in range(len(s)-31) if s[i:i+32]==MARKER]
def analyze(work,selection):
    cases=[];cur=None
    for line in (work/f'{selection}-on.out').read_text().splitlines():
        if line.startswith(('INPUT ','NULL ')):
            cur={'input':kv(line),'reports':[]};cases.append(cur)
        elif line.startswith('REPORT '):cur['reports'].append(kv(line))
        elif line.startswith('OUT '):cur['out']=kv(line)
    traces={};cur=None;pre=None
    for line in (work/f'{selection}-on.err').read_text().splitlines():
        if line.startswith('CASE '):
            key=tuple(map(int,line.split()[1:]));assert key not in traces
            cur={'reports':[],'attempts':0};traces[key]=cur
        elif line.startswith('DRAW '):cur['draw']=kv(line)
        elif line.startswith('PRE '):
            assert pre is None;pre=kv(line)
            i=int(pre['marker']);m=markers(pre['raw'])
            assert i==(m[0] if m else -1), (i,m)
        elif line.startswith('DISPOSITION '):
            d=kv(line);assert pre and pre['start']==d['start'];cur['attempts']+=1
            if d['emit']=='1':cur['reports'].append(pre|d)
            pre=None
    assert pre is None
    groups=defaultdict(list)
    for c in cases:
        inp=c['input'];key=(int(inp['seed']),int(inp.get('arm',-1)),int(inp.get('ideal',0)))
        t=traces.pop(key)
        assert len(t['reports'])==len(c['reports'])
        if key[1]>=0:
            for p in (inp['first'],inp['next']):assert markers(p+MARKER)==[len(p)]
            if key[1]:
                assert sum(a!=b for a,b in zip(inp['first'][1024:1056],MARKER))==key[1]
            groups[(key[0],key[2])].append((key[1],inp,t['draw']))
        print('CASE',*key,'render',inp['renderhash'],'clean',inp.get('cleanhash','-'),'attempts',t['attempts'],c['out'])
        for r,p in zip(c['reports'],t['reports']):
            i=int(p['marker']);raw=p['raw']
            assert all(r[k]==p[k] for k in ('start','mode','B','clean'))
            assert r['payload']==(raw if i<0 else raw[:i])
            assert r['eom']==str(int(i>=0))
            assert len(r['payload'])==int(r['bitlen'])
            assert bytes(int(r['payload'][j:j+8][::-1],2) for j in range(0,len(r['payload'])-7,8)).hex()==r['packed']
            ref=inp.get('first' if r['f']=='1' else 'next','')+MARKER
            overlap=min(len(raw),len(ref))
            err=sum(a!=b for a,b in zip(raw[:overlap],ref[:overlap])) if r['f']=='1' or r['s']=='1' else -1
            d=sum(a!=b for a,b in zip(raw[1024:1056],MARKER)) if len(raw)>=1056 and r['f']=='1' else -1
            print('  REPORT',r['start'],r['mode'],'first',r['f'],'next',r['s'],'exact',r['exact'],'clean',r['clean'],'B',r['B'],'marker',i,'rawbits',len(raw),'overlap',overlap,'raw_errors',err,'near_distance',d,'blocks',r['blocks'])
    assert not traces
    for key,arms in groups.items():
        assert len(arms)==3 and {x[0] for x in arms}=={0,1,8}
        assert len({tuple(sorted(x[2].items())) for x in arms})==1, (key,arms)
        a,b,s=[next(x[1] for x in arms if x[0]==k) for k in (1,8,0)]
        assert a['first'][:1024]==b['first'][:1024]==s['first']
        assert a['first'][1056:]==b['first'][1056:] and a['next']==b['next']==s['next']
        assert a['join']==b['join'] and int(a['join'])>int(s['join'])
        print('PAIRED',key,arms[0][2])
    print('CHECKED',len(cases),'observations',len(groups),'matched draw triplets')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('scratch',type=pathlib.Path);ap.add_argument('selection',choices=['all','first','second','nulls']);ap.add_argument('--reuse',action='store_true');args=ap.parse_args()
    work=args.scratch.resolve();assert ROOT not in work.parents and work!=ROOT,'scratch outside repo required'
    work.mkdir(parents=True,exist_ok=True)
    if not args.reuse:build(work)
    print('trace identity sha256',run(work,args.selection))
    analyze(work,args.selection)
