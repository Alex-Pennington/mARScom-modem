"""598: isolate stage-local DFE feedback vs its input decisions.
Diagnostic ablations only. No truth enters the RX and all admission gates remain.
A fixed stage still computes new output decisions for the next stage's CIR.
"""
import argparse, hashlib, json, os, shutil, subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import linear597 as prev
import quality586 as p
import physical560 as b
from eom555 import replace_once as r

TARGET=((5910301,30,'3200','poor','quiet64',False),
        (5970101,30,'3200','poor','quiet64',False),
        (5970201,36,'6400','poor','quietblock',False))
FRESH=((5980001,36,'3200','awgn','boundary',False),
       (5980101,30,'6400','poor','quiet64',False),
       (5980201,36,'decoy','poor','quietblock',True))
MASKS=(0,1,2,4,7)

def build(root,out,prepared):
    if prepared:
        shutil.copytree(prepared/'source',out/'source')
    else:
        prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src'
    f=src/'appc_rx.cpp'
    s='#include <cstdint>\n#include <cstring>\n'+f.read_text()
    s=r(s,'struct Seg594 {','struct Seg594 {\n  uint64_t design598=14695981039346656037ull;')
    s=r(s,'bool debug, bool cubic, bool first)','bool debug, bool cubic, int stage)')
    s=r(s,'first594(first && m.rate==Rate::R6400 && m.intlv==Intlv::S)','first594(m.rate==Rate::R6400 && m.intlv==Intlv::S)')
    s=r(s,'      if(const char* arm=std::getenv("SINDRI_594_ARM"))arm594=arm;',r'''
      if(const char* arm=std::getenv("SINDRI_598_MASK")) {
        int mask=std::atoi(arm);
        if(mask<0||mask>7||stage<0||stage>=3)std::abort();
        if(mask&(1<<stage))arm594="fixed";
      }''')
    s=r(s,'dbg && it == 0, cfg.cubic_interp, it == 0);','dbg && it == 0, cfg.cubic_interp, it);')
    s=r(s,'      if(trace594){q594.designed=dz.ok;q594.beta=dz.beta;}',r'''
      if(trace594) {
        q594.designed=dz.ok;q594.beta=dz.beta;
        auto mix=[&](double x){uint64_t u;std::memcpy(&u,&x,8);q594.design598^=u;q594.design598*=1099511628211ull;};
        mix(nv);mix(dz.beta);mix(dz.ok);
        for(cd v:g){mix(v.real());mix(v.imag());}
        for(cd v:dz.f){mix(v.real());mix(v.imag());}
        for(cd v:dz.b){mix(v.real());mix(v.imag());}
      }''')
    s=r(s,'if(it==0&&std::getenv("SINDRI_CIR594"))','if(std::getenv("SINDRI_CIR594"))')
    s=r(s,'"C594 %ld %d %zu %d %u %u %u %u %u\\n",\n                      start,int(replay),f0/size_t(fpb),f,d.skip', '"C598 %ld %d %zu %d %zu %u %u %u %u %u\\n",\n                      start,int(replay),f0/size_t(fpb),f,it,d.skip')
    s=r(s,'"S594 %ld %d %zu %d %zu %u %u %u %u %.17g %.17g %.17g %.17g %.17g %.17g %.17g\\n",\n                      start,int(replay),f0/size_t(fpb),f,seg,q.cubic,q.designed,q.changed,q.terms,\n                      q.diff,q.linear,q.energy,q.beta,q.ff,q.fb,q.delta);',
        '"S598 %ld %d %zu %d %zu %zu %u %u %u %u %.17g %.17g %.17g %.17g %.17g %.17g %.17g %016llx\\n",\n                      start,int(replay),f0/size_t(fpb),f,it,seg,q.cubic,q.designed,q.changed,q.terms,\n                      q.diff,q.linear,q.energy,q.beta,q.ff,q.fb,q.delta,(unsigned long long)q.design598);')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup()
    os.environ.pop('SINDRI_594_ARM',None)
    os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1',SINDRI_SP589='1',
                      SINDRI_DFE591='1',SINDRI_STAGE592='1')
    for group,panel in (('target',TARGET),('fresh',FRESH)):
        for seed,snr,fam,ch,edge,null in panel:
            if null:os.environ['SINDRI_NULL_NEXT']='1'
            else:os.environ.pop('SINDRI_NULL_NEXT',None)
            for mask in ('off',*MASKS) if group=='fresh' else MASKS:
                os.environ.pop('SINDRI_598_MASK',None)
                os.environ.pop('SINDRI_CIR594',None)
                if mask!='off':
                    os.environ['SINDRI_CIR594']='1'
                    os.environ['SINDRI_598_MASK']=str(mask)
                b.run(out,f'{group}-{seed}-{mask}',seed,snr,fam,ch,edge,seed,True,1)

def summarize(out,old594=None,old597=None):
    def hashes(path):
        return [v.split()[1:] for v in path.with_suffix('.trace').read_text().splitlines() if v.startswith('H597 ')]
    for group in ('target','fresh'):
        summaries={m:Counter() for m in MASKS[1:]}
        for f in sorted(out.glob(group+'-*-0.jsonl')):
            seed=int(f.stem.split('-')[1]);aa=p.rows(f);hh=hashes(f);assert len(aa)==len(hh)==2
            if group=='fresh':
                off=out/f.name.replace('-0','-off')
                assert p.rows(off)==aa and hashes(off)==hh
            if group=='target':
                prior=(old594/'target-5910301-cubic.jsonl' if seed==5910301 and old594 else
                       old597/f'held-{seed}-cubic.jsonl' if seed!=5910301 and old597 else None)
                if prior:assert p.rows(prior)==aa
                if prior and seed!=5910301:assert hashes(prior)==hh
            for mask,c in summaries.items():
                g=out/f.name.replace('-0',f'-{mask}')
                bb=p.rows(g);assert hashes(g)==hh and len(bb)==2
                if seed==5910301 and mask==1 and old594:assert bb==p.rows(old594/'target-5910301-fixed.jsonl')
                for u,v in zip(aa,bb):
                    c['pairs']+=1
                    for q in ('first','second'):
                        for tag in ('raw','clean'):
                            x=u[q+'_exact'] and (tag=='raw' or u[q+'_clean'])
                            y=v[q+'_exact'] and (tag=='raw' or v[q+'_clean'])
                            for k,z in [('base',x),('arm',y),('gain',y and not x),('loss',x and not y)]:c[f'{q}_{tag}_{k}']+=bool(z)
                        x=u[q+'_clean'] and not u[q+'_exact'];y=v[q+'_clean'] and not v[q+'_exact']
                        for k,z in [('base',x),('arm',y),('new',y and not x),('removed',x and not y)]:c[f'{q}_wrong_{k}']+=bool(z)
                    c['extra_base']+=u['extra_clean'];c['extra_arm']+=v['extra_clean']
                    if u['second_exact'] and v['second_exact']:
                        c['following_matched']+=1;c['following_shift']+=u['second_start']!=v['second_start']
                    print(json.dumps(dict(kind='delivery',mask=mask,file=f.stem,base=u,arm=v)))
        for mask,c in summaries.items():print(json.dumps(dict(kind='paired',group=group,mask=mask,**c)))
    # Inherited synthetic truth, bit, exact full-word re-encode check.
    with TemporaryDirectory(dir=out) as tmp:
        path=Path(tmp)
        for f in out.iterdir():
            if f.suffix in ('.trace','.jsonl') and not f.stem.endswith('-off'):
                (path/f.name).symlink_to(f.resolve())
        prev.prev.prev.summarize(path,None)
    # Only actual matched first-start frames; no zero-fill of missing observations.
    joined=defaultdict(dict)
    for f in sorted(out.glob('*.trace')):
        if f.stem.endswith('-off'):continue
        case=None;segs=defaultdict(dict);frames={};ll={};join=None
        def close():
            if case is None:return
            starts=[k[0] for k in frames if k[1]==0 and k[0]<join-480]
            if not starts:return
            start=starts[0]
            for key,info in frames.items():
                if key[0]!=start:continue
                q=segs[key]
                if not info[0]:assert set(q)==set(range(8)),(f.stem,key,info)
                vals=list(q.values())
                if not vals:continue
                def ratio(i,j):
                    den=sum(v[j] for v in vals)
                    return sum(v[i] for v in vals)/den if den else None
                stage=key[4]
                h=tuple(v[-1] for _,v in sorted(q.items()))
                changed=sum(v[2] for v in vals);terms=sum(v[3] for v in vals)
                tag,arm=f.stem.rsplit('-',1)
                row=dict(kind='frame',file=f.stem,case=case,start=key[0],replay=key[1],block=key[2],frame=key[3],stage=stage+1,
                    skip=info[0],changed=changed,terms=terms,cir_delta=ratio(4,5),feedback=ratio(9,8),fixed_delta=ratio(10,8),
                    input_ll=ll.get(key),out_ll=ll.get((*key[:4],stage+1)),design=h)
                print(json.dumps(row))
                joined[(tag,tuple(case),*key)][int(arm)]=row
        for line in f.read_text().splitlines():
            t=line.split()
            if not t:continue
            if t[0]=='CASE':
                close();case=t[1:];segs=defaultdict(dict);frames={};ll={};join=None
            elif t[0]=='TR560':join=int(t[2])
            elif t[0]=='C598':
                key=tuple(map(int,t[1:6]));val=tuple(map(int,t[6:]))
                if key in frames:assert frames[key]==val
                frames[key]=val
            elif t[0]=='S598':
                key=tuple(map(int,t[1:6]));i=int(t[6]);val=(*map(float,t[7:-1]),t[-1])
                if i in segs[key]:assert segs[key][i]==val
                segs[key][i]=val
            elif t[0]=='LL592':
                key=tuple(map(int,t[1:6]));h=hashlib.sha256(' '.join(t[6:]).encode()).hexdigest()
                if key in ll:assert ll[key]==h
                ll[key]=h
        close()
    for mask in MASKS[1:]:
        c=Counter()
        for key,arms in joined.items():
            if 0 not in arms or mask not in arms:continue
            x,y=arms[0],arms[mask];stage=x['stage']
            c['common']+=1
            same=x['input_ll']==y['input_ll'] and x['input_ll'] is not None
            design=x['design']==y['design']
            # All earlier stages are native iff no lower mask bits set.
            if not (mask&((1<<(stage-1))-1)):
                c['matched_history']+=1
                if not same:c['input_mismatch']+=1
                if not design:c['design_mismatch']+=1
            if same and design:c['same_input_design']+=1
            if mask&(1<<(stage-1)):
                c['fixed_frames']+=1
                assert y['changed']==0 and y['fixed_delta'] in (0,None)
        print(json.dumps(dict(kind='matched',mask=mask,**c)))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--phase',choices=('run','summarize'),required=True)
    ap.add_argument('--old594',type=Path);ap.add_argument('--old597',type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),o,a.prepared);run(o)
    else:summarize(o,a.old594,a.old597)
if __name__=='__main__':main()
