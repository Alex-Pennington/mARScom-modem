"""Disjoint transfer of the first-B-stage linear ablation from 594.
No admission/quality changes. Six seed groups of paired synthetic twins.
All waveform and reference fingerprints verified within each pair.
"""
import argparse,json,os,subprocess
from pathlib import Path
from collections import Counter
import cir594 as prev
import quality586 as p
import physical560 as b
from eom555 import replace_once as r

PANEL=(
    (5970001,36,'3200','awgn','boundary',False),
    (5970101,30,'3200','poor','quiet64',False),
    (5970201,36,'6400','poor','quietblock',False),
    (5970301,36,'decoy','poor','quietblock',True),
    (5970401,27,'6400','poor','boundary',False),
    (5970501,30,'decoy','awgn','quiet64',True),
)
def build(root,out,prepared):
    prev.build(root,out,prepared)
    f=out/'source/paired.cpp';s=f.read_text()
    s='#include <cstdint>\n#include <cstring>\n'+s
    s=r(s,'    const auto cpu_start = std::clock();',r'''
    if(std::getenv("SINDRI_HASH597")) {
        auto mix=[](uint64_t& h,uint64_t v){h^=v;h*=1099511628211ull;};
        uint64_t wav=14695981039346656037ull,fa=wav,fb=wav;
        for(float x:audio){uint32_t y;std::memcpy(&y,&x,4);mix(wav,y);}
        for(auto x:first)mix(fa,x);
        for(auto x:second)mix(fb,x);
        std::fprintf(stderr,"H597 %zu %zu %zu %zu %016llx %016llx %016llx\n",audio.size(),first.size(),second.size(),join,
            (unsigned long long)wav,(unsigned long long)fa,(unsigned long long)fb);
    }
    const auto cpu_start = std::clock();''')
    f.write_text(s)
    src=out/'source/third_party/m110b-appc/src'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')],check=True)
def run(out):
    p.setup()
    os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1')
    for x in ('SINDRI_CIR594','SINDRI_STAGE592','SINDRI_DFE591','SINDRI_SP589'):os.environ.pop(x,None)
    for seed,snr,fam,ch,edge,null in PANEL:
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for arm in ('cubic','linear'):
            os.environ.pop('SINDRI_594_ARM',None)
            if arm=='linear':os.environ['SINDRI_594_ARM']='linear'
            b.run(out,f'held-{seed}-{arm}',seed,snr,fam,ch,edge,seed,True,1)
def stats(out):
    agg=Counter()
    for f in sorted(out.glob('held-*-cubic.jsonl')):
        g=out/f.name.replace('-cubic','-linear')
        def hashes(path):
            return [x.split()[1:] for x in path.with_suffix('.trace').read_text().splitlines() if x.startswith('H597 ')]
        assert hashes(f)==hashes(g) and len(hashes(f))==2
        aa=p.rows(f);bb=p.rows(g);assert len(aa)==len(bb)==2
        for u,v in zip(aa,bb):
            assert all(u[k]==v[k] for k in ('test','seed','snr','arm'))
            agg['pairs']+=1
            for q in ('first','second'):
                for scope in ('exact','cleanexact'):
                    x=bool(u[q+'_exact'] and (scope=='exact' or u[q+'_clean']))
                    y=bool(v[q+'_exact'] and (scope=='exact' or v[q+'_clean']))
                    agg[f'{q}_{scope}_base']+=x;agg[f'{q}_{scope}_linear']+=y
                    agg[f'{q}_{scope}_gain']+=y and not x;agg[f'{q}_{scope}_loss']+=x and not y
            for q in ('wrong','extra_clean'):
                agg[q+'_base']+=u[q];agg[q+'_linear']+=v[q];agg[q+'_new']+=v[q]>u[q];agg[q+'_removed']+=v[q]<u[q]
            for side in ('first','second'):
                x=u[side+'_clean'] and not u[side+'_exact'];y=v[side+'_clean'] and not v[side+'_exact']
                agg[side+'_wrong_base']+=x;agg[side+'_wrong_linear']+=y
                agg[side+'_wrong_new']+=y and not x;agg[side+'_wrong_removed']+=x and not y
            if all(w['second_exact'] and w['second_clean'] for w in (u,v)):
                agg['following_matched']+=1;agg['following_shift']+=u['second_start']!=v['second_start']
            print(json.dumps(dict(kind='pair',seed=u['seed'],test=u['test'],snr=u['snr'],
                base=u,linear=v)))
    print(json.dumps(dict(kind='summary',**agg)))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--prepared',type=Path);ap.add_argument('--phase',choices=('run','summarize'),required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),o,a.prepared);run(o)
    else:stats(o)
if __name__=='__main__':main()
