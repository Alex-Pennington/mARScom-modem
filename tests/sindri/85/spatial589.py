"""589 read-only B-pass soft-disagreement frame attribution.
No changes to quality, guard, replay, selection or delivery.
Test fixed earlier-known probe support, not payload truth or guard relaxation.
"""
import argparse,json,os,subprocess
from pathlib import Path
import quality586 as p
import physical560 as b
from eom555 import replace_once

CPP=r'''
void spatial589(const std::vector<cf>& r,const std::vector<FrameRec>& fb,
                const Mode& m,size_t f0,int variant,const BlockDecode& bd,long start,bool replay) {
    if(m.rate!=Rate::R6400 || m.intlv!=Intlv::S || variant<0) return;
    int fpb=intlv_frames(m.intlv),bps=bits_per_symbol(m.rate),N=intlv_size(m);
    const auto scr=scrambler_frame(bps,variant_scram(variant));
    const auto re=conv_encode_tb_r34(bd.bits,variant_fec(variant));
    const auto tx=interleave(re,intlv_increment(m));
    if(int(tx.size())!=N)std::abort();
    long total_n=0,total_err=0;double total_bad=0,total_mass=0;
    for(int f=0;f<fpb;f++) {
        size_t j=f0+size_t(f);const auto& fr=fb[j];
        double bad=0,mass=0;long err=0,n=0;
        double min_s=1e10,max_s=0;
        for(int s=0;s<kDataLen;s++) {
            if(!fr.erased.empty()&&fr.erased[size_t(s)])continue;
            double sig=fr.s2.empty()?fr.sigma2:double(fr.s2[size_t(s)]);
            min_s=std::min(min_s,sig);max_s=std::max(max_s,sig);
            float z[8]={};
            symbol_llrs(m.rate,fr.y[s],scr[s],sig,z);
            for(int k=0;k<bps;k++) {
                if(z[k]==0)continue;
                double v=std::abs(z[k]);mass+=v;++n;
                if((z[k]<0)!=(tx[(size_t(f)*kDataLen+s)*bps+k]!=0)) {bad+=v;++err;}
            }
        }
        total_n+=n;total_err+=err;total_bad+=bad;total_mass+=mass;
        double earlier=-1,held=-100,coh=0;int changed=0,available=0;
        if(j>0) {
            const auto& prev=fb[j-1];
            if(prev.probe.size()==kProbeLen&&fr.probe.size()==kProbeLen) {
                std::vector<cd> g;
                earlier=probe_fit(r,prev.pk,prev.pbase,prev.probe,&g);
                if(!g.empty()) {
                    auto h=match560(r,fr.pk,prev.pbase,fr.probe,g);
                    held=h.fixed;coh=h.coherence;available=1;
                    changed=fr.pbase!=prev.pbase;
                }
            }
        }
        std::fprintf(stderr,"SP589 %ld %d %zu %d %ld %ld %.17g %.17g %.17g %.17g %.17g %d %.17g %.17g %.17g %d\n",
            start,int(replay),f0/size_t(fpb),f,err,n,bad,mass,fr.sigma2,min_s,max_s,
            available,earlier,held,coh,changed);
    }
    if(total_n!=bd.nbits||total_err!=bd.errors||std::abs(total_bad/total_mass-bd.soft_ber)>1e-12)std::abort();
}
'''
def build(root,out):
    p.build(root,out)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=replace_once(f.read_text(),'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'        blocksB.push_back(br);',r'''        if(!read&&std::getenv("SINDRI_SP589"))
            spatial589(r,fb,m,f0,vB>=0?vB:0,bd,bu.start_sample,cfg.research_skip_start==bu.start_sample);
        blocksB.push_back(br);''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup();os.environ['SINDRI_Q586']='1';os.environ['SINDRI_SP589']='1'
    # Three selected known controls, only the current residuals, not the original seven.
    for seed,fam,edge,null,tag in ((5821101,'3200','boundary',False,'audit-5821101'),
                                  (5840301,'decoy','quietblock',True,'audit-5840301'),
                                  (5860101,'6400','quietblock',False,'control-5860101-diagnostic')):
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        b.run(out,tag,seed,36,fam,'poor',edge,seed,True,1)
    # Four disjoint fresh waveform twins; freeze masks and 0.40 historical
    # prior-only fixed gain floor, not a fit to observed errors.
    for i,(snr,ch,fam,edge,null) in enumerate((
        (36,'poor','6400','quietblock',False),(36,'poor','decoy','quietblock',True),
        (36,'awgn','3200','boundary',False),(30,'poor','3200','quiet64',False))):
        seed=5890001+100*i
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for name in ('off','on'):
            os.environ.pop('SINDRI_SP589',None)
            if name=='on':os.environ['SINDRI_SP589']='1'
            b.run(out,f'fresh-{seed}-{name}',seed,snr,fam,ch,edge,seed,True,1)

def summarize(out,baseline=None):
    for f in sorted(out.glob('fresh-*-off.jsonl')):
        assert p.rows(f)==p.rows(out/f.name.replace('-off','-on')),f
    for f in sorted(out.glob('*.trace')):
        if baseline and (f.stem.startswith('audit') or f.stem.startswith('control')):
            assert p.rows(out/(f.stem+'.jsonl'))==p.rows(baseline/(f.stem+'.jsonl')),f
        case=None;blocks=[]
        for ln in f.read_text().splitlines():
            z=ln.split()
            if not z:continue
            if z[0]=='CASE':case=tuple(z[1:])
            elif z[0]=='SP589':
                start,replay,block,j,err,n=map(int,z[1:7])
                bad,mass,sigma,min_s,max_s=map(float,z[7:12])
                available=int(z[12]);earlier,held,coh=map(float,z[13:16]);change=int(z[16])
                key=(case,start,replay,block)
                if j==0:blocks.append((key,[]))
                assert blocks and blocks[-1][0]==key
                a=blocks[-1][1]
                a.append(dict(j=j,err=err,n=n,bad=bad,mass=mass,available=available,
                       earlier=earlier,held=held,coh=coh,change=change,sigma=sigma,
                       min_s=min_s,max_s=max_s))
        for key,a in blocks:
            # At fixed v0 the traced block is decoded once per second-pass
            # state. Fail rather than silently pool distinct observations.
            assert len(a)==9 and {x['j']for x in a}==set(range(9)),key
            bad=sum(x['bad']for x in a);mass=sum(x['mass']for x in a)
            low=[x for x in a if x['available'] and x['earlier']>=.40 and x['held']<.40]
            unavailable=[x for x in a if not x['available'] or x['earlier']<.40]
            print(json.dumps(dict(file=f.stem,case=key[0],start=key[1],replay=key[2],block=key[3],
                soft=bad/mass if mass else None,errors=sum(x['err']for x in a),
                largest_bad_share=max(x['bad']for x in a)/bad if bad else None,
                low_bad_share=sum(x['bad']for x in low)/bad if bad else None,
                unknown_bad_share=sum(x['bad']for x in unavailable)/bad if bad else None,
                low_frames=len(low),unknown_frames=len(unavailable),frames=a),sort_keys=True))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--phase',choices=('run','summarize'),required=True)
    ap.add_argument('--baseline',type=Path);a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),out);run(out)
    else:summarize(out,a.baseline)
if __name__=='__main__':main()
