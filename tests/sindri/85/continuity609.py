"""609: fresh same-rate interleaver header corruption and causal signed probes.
Research trace only; truth/join used only in post-run scorer.
"""
import argparse, json, os, shutil, subprocess
from pathlib import Path
import presence605 as prev
import quality586 as p
import physical560 as b
import passA600 as pa
from eom555 import replace_once as r

# Freeze before running. Two/three adjacent code errors, no rate change.
# Distinct partial header impairment: only first 7 of each D word changed.
FRESH=((6090101,36,'3200','awgn','boundary',False,'6400S','6400L'),
       (6090102,36,'decoy','poor','quietblock',True,'6400S','6400M'),
       (6090103,36,'decoy','awgn','quietblock',True,'3200VS','3200US'),
       (6090104,36,'6400','poor','boundary',False,'3200VS','3200L'))

def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src'
    f=src/'appc_tx.cpp';s=f.read_text()
    s=r(s,'      else std::abort();\n      const auto h=mode_block(fake);\n      for(size_t i=32;i<71;++i)initial605[i]=h[i];',r'''
      else if(name=="6400L")fake={Rate::R6400,Intlv::L};
      else if(name=="6400M")fake={Rate::R6400,Intlv::M};
      else if(name=="3200US")fake={Rate::R3200,Intlv::US};
      else if(name=="3200L")fake={Rate::R3200,Intlv::L};
      else std::abort();
      const auto h=mode_block(fake);
      for(size_t i=32;i<71;++i)
          if(!std::getenv("SINDRI_PARTIAL609")||(i-32)%13<7)initial605[i]=h[i];''')
    f.write_text(s)
    f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'    std::vector<cd> pilot7_604,pilot8_604;',r'''
    std::vector<cd> g609;
    int lag609=0;
    bool link609=false;
    std::vector<cd> pilot7_604,pilot8_604;''')
    s=r(s,'            if(std::getenv("SINDRI_PRES605")&&frame_in_super>=9&&frame_in_super<=14) {',r'''
            if(std::getenv("SINDRI_CONT609")&&frame_in_super>=7&&frame_in_super<=14) {
                const auto q=probe_seq(+1);
                std::vector<cd> train609(q.begin(),q.begin()+20),curr;
                const double fit=probe_fit(r,k,eq.off,train609,&curr);
                // No truth, future sample fit, or native expected mode sign.
                // Sign on first 20; hold final 11 with six-T/2 guard.
                auto score609=[&](const std::vector<cd>& g,int sign,int begin,int end) {
                    double xx=0,err=0;int n=0;
                    if(g.size()!=13)return -100.;
                    for(long j=2*(k+begin)+eq.off+6;j<=2*(k+end)+eq.off-6;++j) {
                        if(j<0||j>=long(r.size()))continue;
                        cd pred=0;
                        for(int u=0;u<13;++u) {
                            long z=j-eq.off-(u-6);
                            if(z&1)continue;
                            z=z/2-k;
                            if(z>=0&&z<31)pred+=g[u]*q[size_t(z)]*double(sign);
                        }
                        cd v(r[j]);xx+=std::norm(v);err+=std::norm(v-pred);++n;
                    }
                    return xx>0&&n==2*(end-begin)-11?1.-err/xx:-100.;
                };
                double held=score609(curr,+1,20,30);
                double plus=score609(g609,+1,0,19),minus=score609(g609,-1,0,19);
                int sg=plus>minus?+1:-1;
                double fixed=score609(g609,sg,20,30);
                bool qualify=link609 && std::abs(eq.off-lag609)<=2 &&
                    std::max(plus,minus)>=.40&&fixed>=.40&&fit>=.40&&held>=.40;
                if(frame_in_super==7) {
                    sg=-1;qualify=fit>=.40&&held>=.40;
                }
                if(frame_in_super==8&&sg!=+1)qualify=false;
                std::fprintf(stderr,"C609 %ld %d %d %d %d %d %d %d %.17g %.17g %.17g %.17g %.17g\n",
                    start604,int(replay604),int(have_override),frame_in_super,
                    eq.off,lag609,sg,int(qualify),fit,held,plus,minus,fixed);
                link609=qualify;
                if(qualify){for(auto& v:curr)v*=double(sg);g609=curr;lag609=eq.off;}
                else g609.clear();
            }
            if(std::getenv("SINDRI_PRES605")&&frame_in_super>=9&&frame_in_super<=14) {''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out,old):
    for k in list(os.environ):
        if k.startswith('SINDRI_'):os.environ.pop(k)
    p.setup();os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1',SINDRI_DD601='0',
        SINDRI_MODE604='1',SINDRI_PRES605='1',SINDRI_CONT609='1')
    os.environ['SINDRI_NULL_NEXT']='1'
    b.run(out,'target-6000201',6000201,36,'decoy','poor','quietblock',6000201,True,1)
    if old:
        q=out/'target-6000201.jsonl';ref=old/'target-6000201-native.jsonl'
        assert p.rows(q)==p.rows(ref) and pa.hashes(q)==pa.hashes(ref)
    for seed,snr,fam,ch,edge,null,mode,fake in FRESH:
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        os.environ.update(SINDRI_FIRST604=mode,SINDRI_LONG604='1')
        for hdr in ('native','partial','full'):
            for v in ('SINDRI_HEADER605','SINDRI_PARTIAL609'):os.environ.pop(v,None)
            if hdr!='native':os.environ['SINDRI_HEADER605']=fake
            if hdr=='partial':os.environ['SINDRI_PARTIAL609']='1'
            for trace in (0,1):
                os.environ.pop('SINDRI_CONT609',None)
                if trace:os.environ['SINDRI_CONT609']='1'
                b.run(out,f'fresh-{seed}-{hdr}-{trace}',seed,snr,fam,ch,edge,seed,True,1)
            q=out/f'fresh-{seed}-{hdr}-1.jsonl';ref=out/f'fresh-{seed}-{hdr}-0.jsonl'
            assert p.rows(q)==p.rows(ref) and pa.hashes(q)==pa.hashes(ref)

def summarize(out):
    for f in sorted(out.glob('*-1.jsonl'))+[out/'target-6000201.jsonl']:
        score=p.rows(f); hashes=pa.hashes(f)
        if f.stem.startswith('fresh'):
            other=out/f.name.replace('-1.jsonl','-0.jsonl')
            assert p.rows(other)==score and pa.hashes(other)==hashes
            native=out/(f.stem.split('-')[0]+'-'+f.stem.split('-')[1]+'-native-1.jsonl')
            ref=pa.hashes(native)
            assert len(ref)==len(hashes)==2
            for a,z in zip(ref,hashes):
                assert a[:4]==z[:4] and a[5:]==z[5:]
                assert (a[4]==z[4])==('-native-' in f.stem)
        cases=[];case=None
        for line in f.with_suffix('.trace').read_text().splitlines():
            t=line.split()
            if not t:continue
            if t[0]=='T604':
                case={'mode':t[1],'bits':int(t[2]),'join':int(t[3]),'truth':list(map(int,t[5:])),
                      'modes':[],'overrides':[],'pilots':{},'chain':{}}
                cases.append(case)
            elif t[0]=='M604':case['modes'].append(t[1:])
            elif t[0]=='O604':case['overrides'].append(t[1:])
            elif t[0]=='P604':
                key=tuple(map(int,t[1:4]));pf=int(t[4])
                case['pilots'].setdefault(key,{})[pf]=int(t[5])
            elif t[0]=='C609':
                key=tuple(map(int,t[1:4]));pf=int(t[4])
                case['chain'].setdefault(key,{})[pf]=(int(t[7]),int(t[8]))
        assert len(cases)==len(score)
        for c,row in zip(cases,score):
            initial=next((m for m in c['modes'] if m[1:3]==['0','0'] and int(m[0])<c['join']-480),None)
            if initial is None:
                print(json.dumps({'file':f.stem,'case':row['test'],'missing':True}));continue
            st=int(initial[0])
            for ov in c['overrides']:
                if int(ov[0])!=st:continue
                key=(st,int(ov[1]),0)
                ch=c['chain'].get(key,{})
                pi=c['pilots'].get(key,{})
                good=[j for j in range(9,15) if ch.get(j,(0,0))[1]]
                # Entire probe inside first burst (31 symbols x4 samples).
                real=[j for j in range(9,15) if j in pi and pi[j]+124<=c['join']]
                print(json.dumps(dict(file=f.stem,case=row['test'],mode=c['mode'],
                    first_header=initial[3],replay=int(ov[1]),best=ov[4],current_mism=int(ov[3]),
                    best_mism=int(ov[5]),ties=int(ov[6]),restart=int(ov[7]),real=real,
                    qualified=good,wrong_signs=[j for j in good if j in real and ch[j][0]!=c['truth'][j-9]],
                    supported_after_first=[j for j in good if j not in real],
                    complete_correct=len(good)==6 and all(ch[j][0]==c['truth'][j-9] for j in good),
                    first_exact=row['first_exact'],first_clean=row['first_clean'],
                    second_exact=row['second_exact'],second_clean=row['second_clean'],wrong=row['wrong'])))
        print(json.dumps(dict(file=f.stem,delivery=score)))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--old',type=Path);ap.add_argument('--summarize',action='store_true');a=ap.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.summarize:summarize(out)
    else:build(a.root.resolve(),out,a.prepared.resolve() if a.prepared else None);run(out,a.old)
if __name__=='__main__':main()
