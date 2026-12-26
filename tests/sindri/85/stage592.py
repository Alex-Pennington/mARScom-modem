"""Synthetic truth-side attribution of the actual B-stage LLRs and A/B bits.
No receiver truth input or policy changes. Compare only the first acquisition,
native and same-start continuation replay, variant 0, 6400S.
Hypothesis: later B stages increase truth-side wrong LLR mass on residual
blocks despite smaller predicted variance. Report counterexamples, not a gate.
"""
import argparse,json,os,shutil,subprocess
from pathlib import Path
import dfe591 as prev
import quality586 as p
import physical560 as b
from eom555 import replace_once as r

def build(root,out,prepared):
    if prepared:
        shutil.copytree(prepared/'source',out/'source')
    else:
        prev.build(root,out)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=r(f.read_text(),'struct Dfe591 {',r'''
struct Obs592 {
    std::vector<cd> y;
    std::vector<float> s2;
    double sigma=0;
};
struct Dfe591 {
    Obs592 before,after;
''')
    s=r(s,'    auto snapshot591=[&] {',r'''
    bool trace592=trace591 && std::getenv("SINDRI_STAGE592");
    if(trace592 && fr.dfe591.empty())tr591.before={fr.y,fr.s2,fr.sigma2};
    auto snapshot591=[&] {
      if(trace592)tr591.after={fr.y,fr.s2,fr.sigma2};
''')
    s=r(s,'        if(std::getenv("SINDRI_DFE591")) {',r'''
        if(variant==0 && std::getenv("SINDRI_STAGE592")) {
            if(fr.dfe591.size()!=3)std::abort();
            for(int it=0;it<=3;++it) {
                const auto& o=it==0?fr.dfe591[0].before:fr.dfe591[it-1].after;
                if(o.y.size()!=size_t(kDataLen))std::abort();
                std::fprintf(stderr,"LL592 %ld %d %zu %d %d %.17g",start,int(replay),f0/size_t(fpb),f,it,o.sigma);
                for(int k=0;k<kDataLen;++k) {
                    float z[8]={};
                    if(fr.erased.empty()||!fr.erased[size_t(k)])
                      symbol_llrs(m.rate,o.y[k],scr[k],o.s2.empty()?o.sigma:double(o.s2[k]),z);
                    for(int bit=0;bit<bps;++bit)std::fprintf(stderr," %.9g",z[bit]);
                }
                std::fprintf(stderr,"\n");
            }
        }
        if(std::getenv("SINDRI_DFE591")) {''')
    s=r(s,'      if (takeB) {',r'''
      if(!read && m.rate==Rate::R6400 && m.intlv==Intlv::S && std::getenv("SINDRI_STAGE592")) {
        std::fprintf(stderr,"AB592 %ld %d %d %d %ld %ld ",bu.start_sample,int(cfg.research_skip_start==bu.start_sample),locked,vB,eom_at,eomB);
        for(uint8_t bit:all_bits)std::fputc('0'+bit,stderr);
        std::fputc(' ',stderr);
        for(uint8_t bit:bitsB)std::fputc('0'+bit,stderr);
        std::fputc('\n',stderr);
      }
      if (takeB) {''')
    f.write_text(s)
    f=out/'source/paired.cpp'
    s=r(f.read_text(),'    const double cpu_ms =',r'''
    if(std::getenv("SINDRI_STAGE592")) {
        TxConfig ref;ref.mode={Rate::R6400,Intlv::S};
        auto bits=bytes_to_bits(first,ref.msb_first);
        for(int i=31;i>=0;--i)bits.push_back(uint8_t((kEom>>i)&1));
        size_t nb=info_bits_per_block(ref.mode);
        bits.resize(((bits.size()+nb-1)/nb)*nb,0);
        std::fprintf(stderr,"REF592 ");
        for(uint8_t bit:bits)std::fputc('0'+bit,stderr);
        std::fputc('\n',stderr);
        for(size_t j=0;j<bits.size();j+=nb) {
            std::vector<uint8_t> word(bits.begin()+j,bits.begin()+j+nb);
            auto coded=interleave(conv_encode_tb_r34(word,ref.fec),intlv_increment(ref.mode));
            std::fprintf(stderr,"COD592 %zu ",j/nb);
            for(uint8_t bit:coded)std::fputc('0'+bit,stderr);
            std::fputc('\n',stderr);
        }
    }
    const double cpu_ms =''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup()
    os.environ.update(SINDRI_Q586='1',SINDRI_SP589='1',SINDRI_DFE591='1')
    for seed,snr,fam,ch,edge,null,tag in (
        (5910301,30,'3200','poor','quiet64',False,'audit-5910301'),
        (5840301,36,'decoy','poor','quietblock',True,'audit-5840301'),
        (5860101,36,'6400','poor','quietblock',False,'control-5860101-diagnostic'),
        (5920001,36,'3200','awgn','boundary',False,'fresh-5920001'),
        (5920101,30,'3200','poor','quiet64',False,'fresh-5920101')):
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        if tag.startswith('fresh'):
            os.environ.pop('SINDRI_STAGE592',None)
            b.run(out,tag+'-off',seed,snr,fam,ch,edge,seed,True,1)
            tag+='-on'
        os.environ['SINDRI_STAGE592']='1'
        b.run(out,tag,seed,snr,fam,ch,edge,seed,True,1)

def summarize(out,baseline):
    for f in sorted(out.glob('*.jsonl')):
        if '-off' in f.stem:assert p.rows(f)==p.rows(out/f.name.replace('-off','-on')),f
        elif baseline and f.stem.startswith(('audit','control')):
            n='fresh-5910301-on.jsonl' if f.stem=='audit-5910301' else f.name
            assert p.rows(f)==p.rows(baseline/n),f
    for f in sorted(out.glob('*.trace')):
        if '-off' in f.stem:continue
        case=None;groups=[];pending={};ref='';coded={};join=None;native={}
        def close():
            if case is None:return
            assert ref and coded and join is not None,(f.name,case)
            starts=[z[0] for z,_ in groups if z[0]<join-480 and z[1]==0 and z[2] in (-1,0) and z[3] in (-1,0)]
            if not starts:
                print(json.dumps(dict(file=f.stem,case=case,coverage='no matching initial B block')))
                return
            start=starts[0];nb=len(ref)//len(coded)
            seen=set()
            for z,ll in groups:
                st,replay,va,vb,ea,eb,*bits=z
                if st!=start or va not in (-1,0) or vb not in (-1,0):continue
                A,B=bits
                for blk,tx in sorted(coded.items()):
                    if not any(k[0]==blk for k in ll):continue
                    assert len(tx)==9216
                    stage=[]
                    for it in range(4):
                        frames=[ll[blk,j,it] for j in range(9)]
                        err=nonzero=0;bad=mass=0.;variance=0.
                        for j,(sigma,vals) in enumerate(frames):
                            assert len(vals)==1024
                            variance+=sigma/9
                            for k,v in enumerate(vals):
                                if v==0:continue
                                error=(v<0)!=(tx[j*1024+k]=='1')
                                err+=error;nonzero+=1;mass+=abs(v);bad+=abs(v)*error
                        stage.append(dict(err=err,n=nonzero,soft=bad/mass if mass else None,bad=bad,sigma=variance))
                    target=ref[blk*nb:(blk+1)*nb]
                    def cmp(bits):
                        actual=bits[blk*nb:(blk+1)*nb]
                        payload_n=min(nb,max(0,int(case[3])-blk*nb),len(actual))
                        return dict(n=len(actual),wrong=sum(x!=y for x,y in zip(actual,target)),
                                    payload_n=payload_n,payload_wrong=sum(x!=y for x,y in zip(actual[:payload_n],target[:payload_n])))
                    
                    # The true full-word B case is an independent check of reference and trace alignment.
                    if cmp(B)['n']==nb and cmp(B)['wrong']==0:
                        q=native[st,replay,'B',blk]
                        for err,n,soft in q:
                            assert (err,n)==(stage[3]['err'],stage[3]['n'])
                            assert abs(soft-stage[3]['soft'])<1e-8
                    row=json.dumps(dict(file=f.stem,case=case,start=st,replay=replay,block=blk,eomA=ea,eomB=eb,A=cmp(A),B=cmp(B),stage=stage))
                    if row not in seen:print(row);seen.add(row)
        for line in f.read_text().splitlines():
            z=line.split()
            if not z:continue
            if z[0]=='CASE':
                close();case=z[1:];groups=[];pending={};ref='';coded={};join=None;native={}
            elif z[0]=='TR560':join=int(z[2])
            elif z[0]=='LL592':
                st,rep,blk,j,it=map(int,z[1:6])
                group=pending.setdefault((st,rep),{})
                key=(blk,j,it)
                val=(float(z[6]),list(map(float,z[7:])))
                if key in group:assert group[key]==val
                group[key]=val
            elif z[0]=='AB592':
                ids=tuple(map(int,z[1:7]));bits=(z[7:] + ['', ''])[:2]
                groups.append((ids+tuple(bits),pending.pop(ids[:2],{})))
            elif z[0]=='Q586B':
                key=(int(z[1]),int(z[2]),z[3],int(z[4]))
                native.setdefault(key,[]).append((int(z[10]),int(z[11]),float(z[7])))
            elif z[0]=='REF592':ref=z[1]
            elif z[0]=='COD592':coded[int(z[1])]=z[2]
        close()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--phase',choices=('run','summarize'),required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--baseline',type=Path)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),out,a.prepared);run(out)
    else:summarize(out,a.baseline)
if __name__=='__main__':main()
