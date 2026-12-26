"""601: causal DD-only RLS/PLL ablation; known probe training,
hard history shift, gates and B paths untouched. No policy deployment.
"""
import argparse,json,os,shutil,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import passA600 as prev
import quality586 as p
import physical560 as b
import stage592
from eom555 import replace_once as r

TARGET=(prev.TARGET[0],prev.TARGET[3],prev.FRESH[2])
FRESH=((6010001,36,'3200','awgn','boundary',False),
       (6010101,30,'6400','poor','quiet64',False),
       (6010201,36,'decoy','poor','quietblock',True))
MASKS=(0,1,2,3)

def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'void update(const std::vector<cd>& u, cd y, cd d, bool adapt = true) {',
          'void update(const std::vector<cd>& u, cd y, cd d, bool adapt = true, unsigned ddmask601=0) {')
    s=r(s,'    if (adapt) {\n      std::vector<cd> pi(n);','    if (adapt && !(ddmask601&1u)) {\n      std::vector<cd> pi(n);')
    s=r(s,'    if (adapt && std::abs(d) > 1e-6 && std::abs(y) > 1e-6) {','    if (adapt && !(ddmask601&2u) && std::abs(d) > 1e-6 && std::abs(y) > 1e-6) {')
    s=r(s,'      bool trace600=!read',r'''
      unsigned ddmask601=0;
      if(!read && m.rate==Rate::R6400 && m.intlv==Intlv::S)
        if(const char* mask=std::getenv("SINDRI_DD601")) {
          int a=std::atoi(mask);if(a<0||a>3)std::abort();ddmask601=unsigned(a);
        }
      bool trace600=!read''')
    s=r(s,'          eq.update(u,y,dd,rel);','          eq.update(u,y,dd,rel,ddmask601);')
    s=r(s,'          fr.dd600.push_back(d);',r'''
          if((ddmask601&1u) && d.tap_delta!=0)std::abort();
          if((ddmask601&2u) && (d.phase_delta!=0||d.freq_delta!=0))std::abort();
          fr.dd600.push_back(d);''')
    s=r(s,'        } else eq.update(u,y,dd,rel);','        } else eq.update(u,y,dd,rel,ddmask601);')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup()
    for k in ('SINDRI_594_ARM','SINDRI_598_MASK','SINDRI_CIR594'):os.environ.pop(k,None)
    os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1',SINDRI_SP589='1',SINDRI_DFE591='1',SINDRI_STAGE592='1',SINDRI_A600='1')
    for group,panel in (('target',TARGET),('fresh',FRESH)):
        for seed,snr,fam,ch,edge,null in panel:
            if null:os.environ['SINDRI_NULL_NEXT']='1'
            else:os.environ.pop('SINDRI_NULL_NEXT',None)
            for mask in MASKS:
                os.environ['SINDRI_DD601']=str(mask)
                b.run(out,f'{group}-{seed}-{mask}',seed,snr,fam,ch,edge,seed,True,1)
def summarize(out,old):
    for group in ('target','fresh'):
        accum={m:Counter() for m in MASKS[1:]}
        for f in sorted(out.glob(group+'-*-0.jsonl')):
            seed=int(f.stem.split('-')[1]);a=p.rows(f);h=prev.hashes(f)
            if group=='target' and old:
                q=old/(('target' if seed<6000000 else 'fresh')+f'-{seed}-on.jsonl')
                assert p.rows(q)==a and prev.hashes(q)==h
            for mask,c in accum.items():
                g=out/f.name.replace('-0',f'-{mask}')
                v=p.rows(g);assert prev.hashes(g)==h and len(v)==len(a)==2
                for u,w in zip(a,v):
                    c['pairs']+=1
                    for side in ('first','second'):
                        for quality in ('raw','clean'):
                            x=bool(u[side+'_exact'] and (quality!='clean' or u[side+'_clean']))
                            y=bool(w[side+'_exact'] and (quality!='clean' or w[side+'_clean']))
                            for tag,z in [('base',x),('arm',y),('gain',y and not x),('loss',x and not y)]:
                                c[f'{side}_{quality}_{tag}']+=z
                        x=bool(u[side+'_clean'] and not u[side+'_exact']);y=bool(w[side+'_clean'] and not w[side+'_exact'])
                        for tag,z in [('base',x),('arm',y),('new',y and not x),('removed',x and not y)]:
                            c[f'{side}_wrong_{tag}']+=z
                    c['extra_base']+=u['extra_clean'];c['extra_arm']+=w['extra_clean']
                    c['shift']+=u['second_exact'] and w['second_exact'] and u['second_start']!=w['second_start']
                    print(json.dumps(dict(kind='delivery',group=group,mask=mask,seed=seed,base=u,arm=w)))
        for mask,c in accum.items():print(json.dumps(dict(kind='paired',group=group,mask=mask,**c)))
    # All selected A/B payload/guard results using the existing independent coded reference.
    stage592.summarize(out,None)
    # Pass-A native trace: verify actual first-stage sample equality, disabled update directions.
    for mask in MASKS:
        print(json.dumps(dict(kind='trace_mask',mask=mask)))
        with TemporaryDirectory(dir=out) as tmp:
            t=Path(tmp)
            for f in out.iterdir():
                if f.suffix in ('.trace','.jsonl') and f.stem.endswith('-'+str(mask)):
                    seed=f.stem.split('-')[1]
                    (t/('target-'+seed+'-on'+f.suffix)).symlink_to(f.resolve())
            prev.summarize(t,None)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--old',type=Path);ap.add_argument('--phase',choices=('run','summarize'),required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),o,a.prepared);run(o)
    else:summarize(o,a.old)
if __name__=='__main__':main()
