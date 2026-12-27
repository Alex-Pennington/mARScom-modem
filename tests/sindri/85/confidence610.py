"""610: real native pass A and successive B frames against synthetic TX symbols.
No flags, thresholds, decoded payload, or decoder choice changed.
"""
import argparse, collections, json, math, os, shutil, subprocess
from pathlib import Path
from eom555 import replace_once as r

# Six disjoint clusters; short, long, embedded marker, noise-only control each.
FRESH=((6100101,'awgn',36),(6100102,'awgn',27),(6100103,'moderate',32),
       (6100104,'poor',36),(6100105,'poor',30),(6100106,'poor',22))
TRACE=r'''
      if (!read && std::getenv("SINDRI_CONF610") && m.rate==Rate::R6400 && m.intlv==Intlv::S) {
        auto sc = scrambler_frame(4, ScramForm::FiboRight);
        auto dump610=[&](const std::vector<FrameRec>& v,size_t stage) {
          for(size_t j=0;j<v.size();++j) {
            const auto& fr=v[j];
            if(fr.y.size()!=size_t(kDataLen)||fr.dec.size()!=size_t(kDataLen))std::abort();
            if(!fr.s2.empty()&&fr.s2.size()!=size_t(kDataLen))std::abort();
            if(!fr.erased.empty()&&fr.erased.size()!=size_t(kDataLen))std::abort();
            std::fprintf(stderr,"F610 %ld %d %zu %zu %ld %d %d %d %.17g\n",
                bu.start_sample,int(have_override),stage,j,fr.k0-k_sync,
                int(fr.lost),int(fr.slipped),fr.base,fr.sigma2);
            for(int i=0;i<kDataLen;++i) {
              const double v2=fr.s2.empty()?fr.sigma2:fr.s2[i];
              const bool erased=!fr.erased.empty()&&fr.erased[i];
              float z[8]={};
              if(!erased)symbol_llrs(m.rate,fr.y[i],sc[i],v2,z);
              std::fprintf(stderr,"S610 %d %d %.17g %.17g %.17g %.17g %.17g %.9g %.9g %.9g %.9g\n",
                 i,int(erased),fr.y[i].real(),fr.y[i].imag(),fr.dec[i].real(),fr.dec[i].imag(),v2,z[0],z[1],z[2],z[3]);
            }
          }
        };
        dump610(frames,0);
        for(size_t i=0;i<passes.size();++i) dump610(passes[i].frames,i+1);
      }
'''
HARNESS=r'''
#include "appc_tx.h"
#include "appc_rx.h"
#include "channel.h"
#include "channel/appe_channel.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using namespace appc;

uint64_t hash610(const std::vector<float>& x) {
    uint64_t h=14695981039346656037ull;
    for(float a:x){uint32_t q;std::memcpy(&q,&a,4);h^=q;h*=1099511628211ull;}
    return h;
}
int main(int argc,char** argv) {
    if(argc!=5)return 2;
    auto seed=std::stoull(argv[1]);std::string channel=argv[2],kind=argv[4];
    ChannelConfig c;if(!channel_preset(channel,c))return 2;
    c.seed=seed;c.snr_db=std::stod(argv[3]);
    TxConfig tx;tx.mode={Rate::R6400,Intlv::S};tx.tail_silence_s=0;
    TxConfig nxt;nxt.mode={Rate::R3200,Intlv::S};nxt.lead_silence_s=0;
    const size_t block=info_bits_per_block(tx.mode)/8;
    std::mt19937 g(0x6100b5edu^uint32_t(seed));
    std::vector<uint8_t> bytes(block+20+g()%(block/4)),second(64,0xa5);
    for(auto& v:bytes)v=uint8_t(g());
    const size_t mark=8+g()%(block/4);
    if(kind=="short")bytes.resize(mark);
    if(kind=="embedded"){
      for(int i=0;i<32;++i) {
        size_t j=mark+i/8;
        if(i%8==0)bytes[j]=0;
        bytes[j]|=((kEom>>(31-i))&1u)<<(i%8);
      }
      std::fill(bytes.begin()+mark+4,bytes.begin()+block,0);
    }
    auto bb=tx_baseband(tx,bytes);
    const size_t join=bb.size();
    auto nb=tx_baseband(nxt,second);bb.insert(bb.end(),nb.begin(),nb.end());
    auto audio=apply_channel(bb,kTxRate,c,tx.level,tx.lead_silence_s*kTxRate,
                            bb.size()-nxt.tail_silence_s*kTxRate);
    appe::Config f;f.bp_lo_hz=300;f.bp_hi_hz=2700;
    auto filter=appe::audio_filter(f,int(kTxRate));
    std::vector<double> filtered(audio.begin(),audio.end());appe::run_biquads(filter,filtered);
    audio.assign(filtered.begin(),filtered.end());
    const bool null=kind=="null";
    if(null){
        // Matched total filtered input RMS, independent noise (not same SNR as signal).
        double sum=0;for(float x:audio)sum+=double(x)*x;
        std::mt19937 ng(uint32_t(seed)^0x610d3c09u);std::normal_distribution<double> nd;
        for(double& z:filtered)z=nd(ng);
        appe::run_biquads(appe::audio_filter(f,int(kTxRate)),filtered);
        double q=0;for(auto z:filtered)q+=z*z;
        for(size_t i=0;i<audio.size();++i)audio[i]=float(filtered[i]*std::sqrt(sum/q));
    }
    std::printf("INPUT %llu %s %s %zu %zu %zu %016llx\n",
        (unsigned long long)seed,channel.c_str(),kind.c_str(),audio.size(),join,bytes.size(),(unsigned long long)hash610(audio));
    if(!null) {
        // Public TX symbols, never passed into RX. Independently identify nibble
        // from each actual TX constellation point and its transmitted scrambler.
        auto sy=tx_symbols(tx,bytes);auto sc=scrambler_frame(4,tx.scram);
        const size_t nf=((bytes.size()*8+32+info_bits_per_block(tx.mode)-1)/info_bits_per_block(tx.mode))*intlv_frames(tx.mode.intlv);
        if(nf>=72||sy.size()!=kSyncLen+kModeBlockLen+nf*kFrameLen)std::abort();
        for(size_t j=0;j<nf;++j)for(int i=0;i<kDataLen;++i){
            cf pt=sy[kSyncLen+kModeBlockLen+j*kFrameLen+i];
            int v=-1;for(int n=0;n<16;++n)if(pt==map_symbol(tx.mode.rate,n,sc[i])){
                if(v!=-1)std::abort();v=n;
            }
            if(v<0)std::abort();
            std::printf("R %zu %d %d %.17g %.17g\n",j,i,v,double(pt.real()),double(pt.imag()));
        }
    }
    RxConfig cfg;
    const auto out=decode_audio(audio,kTxRate,cfg);
    int first=0,following=0,wrong=0,extra=0;
    for(size_t j=0;j<out.size();++j){
        const auto& b=out[j];
        const bool isfirst=!null&&std::abs(b.start_sample-long(tx.lead_silence_s*kTxRate))<=120;
        const bool issecond=!null&&std::abs(b.start_sample-long(join))<=120;
        const auto& expected=isfirst?bytes:second;
        bool exact=(isfirst||issecond)&&b.eom_seen&&b.bits.size()==expected.size()*8&&b.bytes==expected;
        if(isfirst)first+=exact;if(issecond)following+=exact;
        if(b.clean&&!exact)++wrong;
        if(!isfirst&&!issecond&&b.clean)++extra;
        std::printf("DEL %ld %s %d %d %zu %d %d %d %d %zu",b.start_sample,mode_name(b.mode).c_str(),
            int(b.eom_seen),int(b.clean),b.bits.size(),int(isfirst),int(issecond),int(exact),int(b.second_pass),b.blocks.size());
        for(const auto& v:b.blocks)std::printf(" %.17g %.17g %.17g %d",v.raw_ber,v.soft_ber,v.snr_db,v.erased);
        std::printf(" ");
        for(auto bit:b.bits)std::putchar('0'+bit);std::puts("");
    }
    std::printf("RESULT %zu %d %d %d %d\n",out.size(),first,following,wrong,extra);
}
'''

def build(root,out):
    src=out/'source';shutil.copytree(root/'third_party/m110b-appc/src',src)
    f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'      bool takeB = !blocksB.empty() &&',TRACE+'\n      bool takeB = !blocksB.empty() &&')
    f.write_text(s);h=out/'harness.cpp';h.write_text(HARNESS)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
        '-I'+str(root/'third_party/m110-modem/src'),*map(str,sorted(src.glob('*.cpp'))),str(h),'-o',str(out/'native')],check=True)

def run(out):
    env={k:v for k,v in os.environ.items() if not k.startswith(('SINDRI_','APPC_'))}
    for seed,ch,snr in FRESH:
        for kind in ('short','long','embedded','null'):
            tag=f'{seed}-{kind}'
            for trace in (0,1):
                e=dict(env)
                if trace:e['SINDRI_CONF610']='1'
                with (out/f'{tag}-{trace}.txt').open('w') as f,(out/f'{tag}-{trace}.trace').open('w') as t:
                    subprocess.run([out/'native',str(seed),ch,str(snr),kind],env=e,stdout=f,stderr=t,check=True)
            assert (out/f'{tag}-0.txt').read_bytes()==(out/f'{tag}-1.txt').read_bytes(),tag
            print(tag,'paired',flush=True)

def summarize(out):
    counts=collections.Counter()
    for f in sorted(out.glob('*-1.txt')):
        assert f.read_bytes()==(out/f.name.replace('-1.txt','-0.txt')).read_bytes()
        ref={};deliveries=[];result=None
        for l in f.read_text().splitlines():
            t=l.split()
            if t[0]=='R':ref[int(t[1]),int(t[2])]=(int(t[3]),complex(float(t[4]),float(t[5])))
            elif t[0]=='DEL':deliveries.append(t[1:])
            elif t[0]=='RESULT':result=list(map(int,t[1:]))
        assert result is not None
        counts['paired']+=1
        first=next((d for d in deliveries if d[5]=='1' and d[1]=='6400S'),None)
        if not ref or first is None:
            print(json.dumps(dict(file=f.stem,result=result,coverage='null' if not ref else 'no matched first mode')))
            if ref:counts['missing_first']+=1
            continue
        st=int(first[0]); rows={};cur=None
        for l in f.with_suffix('.trace').read_text().splitlines():
            t=l.split()
            if not t:continue
            if t[0]=='F610':
                _,start,ov,stage,j,k,lost,slipped,base,sigma=t
                key=tuple(map(int,(stage,j)))
                if int(start)!=st or int(ov)!=0:cur=None;continue
                val=dict(k=int(k),lost=int(lost),slipped=int(slipped),base=int(base),sigma=float(sigma),samples=[])
                assert key not in rows,(f.stem,key)
                rows[key]=cur=val
            elif t[0]=='S610' and cur is not None:
                i,era=map(int,t[1:3]);assert i==len(cur['samples'])
                y,yi,d,di,v,*ll=map(float,t[3:])
                cur['samples'].append((era,complex(y,yi),complex(d,di),v,ll))
        # Compare only common physical first-burst frames, nominal coordinates,
        # exclude any slip in any stage and explicit erasures; never infer missing truth.
        nref=len(ref)//256
        counts['truth_frames']+=nref
        for j in range(nref):
            a=[rows.get((it,j)) for it in range(4)]
            if any(z is None for z in a):
                counts['missing_frame']+=1;continue
            if any(z['slipped'] or z['k']!=184+103+j*287 for z in a):
                counts['slipped_or_unmatched']+=1;continue
            assert all(len(z['samples'])==256 for z in a)
            indices=[i for i in range(256) if all(not z['samples'][i][0] for z in a)]
            if len(indices)!=256:
                counts['erased_frame']+=1;continue
            counts['matched_frame']+=1
            stages=[]
            for z in a:
                sw=ber=nb=0;bad=mass=actual=pred=0.
                for i in indices:
                    v,pt=ref[j,i];_,y,d,var,ll=z['samples'][i]
                    assert all(math.isfinite(x) for x in [y.real,y.imag,d.real,d.imag,var,*ll]) and var>=0
                    sw+=abs(d-pt)>1e-6;actual+=abs(y-pt)**2;pred+=var
                    for bit,l in enumerate(ll):
                        if l==0:continue
                        wrong=(l<0)!=bool((v>>(3-bit))&1)
                        ber+=wrong;nb+=1;mass+=abs(l);bad+=abs(l)*wrong
                stages.append(dict(lost=z['lost'],symbol_wrong=sw,bit_wrong=ber,bits=nb,soft=bad/mass if mass else None,
                    actual=actual/256,pred=pred/256,frame_sigma=z['sigma']))
            print(json.dumps(dict(file=f.stem,frame=j,first_exact=int(first[7]),first_clean=int(first[3]),stage=stages)))
        print(json.dumps(dict(file=f.stem,result=result,first=first[:10],reference_frames=nref)))
    print(json.dumps(dict(counts=counts)))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=('run','summarize'),required=True);z=a.parse_args()
    out=z.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if z.phase=='run':build(z.root.resolve(),out);run(out)
    else:summarize(out)
if __name__=='__main__':main()
