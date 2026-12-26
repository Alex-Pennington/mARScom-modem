# SPDX-License-Identifier: GPL-3.0-or-later
"""Known earlier WID 0 chips at independently measured preamble lag.
Trace-only: known dibits are available for two earlier words only. The
target word records pre-update finger powers, never correlations or scores.
Fresh synthetic pairs share payload, direct waveform, and noise exactly;
only secondary path amplitude changes. Not an acceptance panel.
"""
import argparse,json,os,shutil,subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import eligibility587 as ev
import boundary587 as b
import rake588 as r

TX=r'''
static void field590(std::vector<cplx>& chips,const int* pn,int value,int n) {
    std::vector<int> d(n); for(int i=0;i<n;++i)d[i]=(value>>(2*(n-1-i)))&3;
    for(int c:walsh_section(pn,d.data(),n,true))chips.push_back(psk8(c));
}
static std::vector<double> tx590(const std::vector<int>& bits) {
    constexpr int sr=9600,sps=4;
    std::vector<cplx> chips;
    for(int count=19;count>=0;--count) {
        for(int c:walsh_section(kFixedPN,kFixedNine,9,true))chips.push_back(psk8(c));
        int cb=-1,wb=-1;
        for(int i=count;i<256;i+=32){int x=-1;if(count_from_bits(i,x)&&x==count){cb=i;break;}}
        for(int i=0;i<1024;++i){auto w=wid_from_bits(i);
            if(w.waveform==0&&w.interleaver==1&&w.constraint==7&&w.checksum_ok){wb=i;break;}}
        if(cb<0||wb<0)std::abort();
        field590(chips,kCountPN,cb,kCountSyms);field590(chips,kWidPN,wb,kWidSyms);
    }
    auto ip=interleaver_params(0,1);
    const ConvCode code=ConvCode::make(false);
    std::vector<int> payload=bits;
    for(int i=31;i>=0;--i)payload.push_back((kEOM>>i)&1);
    while(payload.size()%40)payload.push_back(0);
    for(size_t block=0;block<payload.size();block+=40) {
        int word[80]{};
        for(int j=0;j<40;++j){
            int h=0;for(int k=1;k<=6;++k)h|=payload[block+(j+6-k)%40]<<(k-1);
            int pair=code.out(h,payload[block+(j+6)%40]);
            word[(2*j*ip->increment)%80]=pair&1;
            word[((2*j+1)*ip->increment)%80]=(pair>>1)&1;
        }
        for(int i=0;i<40;++i)for(int j=0;j<32;++j)
            chips.push_back(psk8(walsh_scrambler()[(32*i+j)%kWalshScrLen]+walsh_chip(2*word[2*i]+word[2*i+1],i==39,j)));
    }
    auto taps=srrc_taps(sps,8,kRolloff);
    size_t lead=sr/5; std::vector<cplx> bb(2*lead+chips.size()*sps);
    for(size_t i=0;i<chips.size();++i)for(size_t j=0;j<taps.size();++j)
        bb[lead+i*sps-taps.size()/2+j]+=chips[i]*taps[j];
    std::vector<double> out(bb.size());
    double peak=0;
    for(size_t i=0;i<out.size();++i){out[i]=(bb[i]*std::polar(1.0,2*M_PI*kCarrierHz*(i%sr)/sr)).real();peak=std::max(peak,std::abs(out[i]));}
    for(auto& x:out)x*=.9/peak;
    return out;
}
'''
PRE=r'''
#include <map>
#include <string>
#include <fstream>
struct Known590 {int delay; std::string bits;};
inline std::map<long,Known590> known590;
'''
LOGGER=r'''
            if(ip->input_bits==40 && std::getenv("SINDRI_PATH590")) {
                long bi=(pos-in.start_sym)/(nsym*kWalshLen);
                auto it=known590.find(bi);
                if(it!=known590.end()) {
                    const auto &spec=it->second;
                    int lag=spec.delay, measured=i==0?in.path_delay():999;
                    int lo=int(std::floor(double(lag)/in.sps)),hi=int(std::ceil(double(lag)/in.sps));
                    if(lo>=-R && hi<=R && lo!=0 && hi!=0) {
                        double ratio_lo=pw[lo+R]/std::max(fing_min,1e-300),
                               ratio_hi=pw[hi+R]/std::max(fing_min,1e-300);
                        double ec=0,oc=0,el=0,ol=0;
                        // Never compute known-code correlations for the target
                        // word: its input label is "-" rather than bits.
                        if(spec.bits!="-") {
                            int word[80]{};
                            for(int j=0;j<40;++j){
                                int h=0;for(int k=1;k<=6;++k)h|=(spec.bits[(j+6-k)%40]-'0')<<(k-1);
                                int pair=code.out(h,spec.bits[(j+6)%40]-'0');
                                word[(2*j*ip->increment)%80]=pair&1;
                                word[((2*j+1)*ip->increment)%80]=(pair>>1)&1;
                            }
                            int d=2*word[2*i]+word[2*i+1];
                            cplx atlag[4];
                            walsh_corr(in,pos+(long)i*kWalshLen,off,alt,atlag,nullptr,wr,tau+lag);
                            ec=std::norm(acc[d]);el=std::norm(atlag[d]);
                            for(int k=0;k<4;++k)if(k!=d){oc+=std::norm(acc[k])/3;ol+=std::norm(atlag[k])/3;}
                        }
                        std::fprintf(stderr,"PATH590 %ld %d %d %d %.17g %.17g %.17g %.17g %.17g %.17g\n",
                            bi,i,measured,in.sps,ratio_lo,ratio_hi,ec,oc,el,ol);
                    }
                }
            }
            // Neighbouring correlations train the second pass.'''
def build(root,out):
    dst=out/'source'
    shutil.copytree(root/'third_party/m110-modem/src/m110d',dst/'m110d')
    f=dst/'m110d/appd_walsh.h'
    f.write_text(b.once(f.read_text(),'            // Neighbouring correlations train the second pass.',LOGGER))
    cpp=PRE+b.CPP
    cpp=b.once(cpp,'int main(int argc,char**argv) {',TX+r'''
int main(int argc,char**argv) {
  if(argc==4&&std::string(argv[1])=="tx") {
    std::ifstream f(argv[2]);std::string s;f>>s;std::vector<int> bits;
    for(char c:s){if(c!='0'&&c!='1')return 4;bits.push_back(c-'0');}
    auto x=tx590(bits);std::ofstream o(argv[3],std::ios::binary);
    o.write(reinterpret_cast<const char*>(x.data()),x.size()*sizeof(double));return !o;
  }
  if(const char* p=std::getenv("SINDRI_PATH590")){
    std::ifstream f(p);long i;Known590 k;
    while(f>>i>>k.delay>>k.bits) {
        if(k.bits!="-"&&(k.bits.size()!=40||k.bits.find_first_not_of("01")!=std::string::npos))return 5;
        known590.emplace(i,k);
    }
  }''')
    (dst/'probe.cpp').write_text(cpp)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0','-I'+str(dst),str(dst/'probe.cpp'),'-o',str(out/'probe')],check=True)

def measure(exe,folder,audio,known,index,lag):
    # The only reference supplied to native logger is strictly before index.
    assert len(known)==80 and lag!=0
    file=folder/'known';file.write_text(''.join(f'{index-2+i} {lag} '+''.join(map(str,known[40*i:40*(i+1)]))+'\n' for i in range(2))+f'{index} {lag} -\n')
    env=dict(os.environ);env.pop('SINDRI_PATH590',None)
    base=subprocess.run([exe,audio],env=env,capture_output=True,text=True,check=True)
    env['SINDRI_PATH590']=str(file)
    audit=subprocess.run([exe,audio],env=env,capture_output=True,text=True,check=True)
    assert base.stdout==audit.stdout
    rows={}
    for ln in audit.stderr.splitlines():
        p=ln.split()
        if p[0:1]!=['PATH590']:continue
        assert len(p)==11
        bl,s,lag_est,sps=map(int,p[1:5]);v=list(map(float,p[5:]))
        rows.setdefault(bl,[]).append([s,lag_est,sps,*v])
    def summarize(i):
        z=np.array(rows.get(i,[]))
        if len(z)!=40:return dict(symbols=len(z))
        assert list(z[:,0])==list(range(40))
        p=z[:,3:5];c=z[:,5:].sum(axis=0)
        if i==index:assert not np.any(c)
        return dict(symbols=len(z),measured=int(z[0,1]),sps=int(z[0,2]),
                    active_any=int(np.sum(np.max(p,axis=1)>1)),start=p[0].tolist(),end=p[-1].tolist(),
                    center_ratio=float(c[0]/max(c[1],1e-300)),lag_ratio=float(c[2]/max(c[3],1e-300)),
                    lag_center=float(c[2]/max(c[0],1e-300)))
    prior=[summarize(i) for i in (index-2,index-1)]
    # Predeclared necessary support: both earlier known words show positive
    # discrimination >2 (existing factor-two numerical floor, not a p-value).
    supported=all(x.get('lag_ratio',0)>2 for x in prior)
    return b.parse_result(base.stdout),dict(prior=prior,target=summarize(index),support=supported)

def archive(root,out):
    targets,old_controls=r.choose(root);used=set(b.choose(root))|set(old_controls)
    chosen=[]
    for p in targets:
        label,(_,bs)=ev.record(p)
        for x in bs:
            i=x['i']
            if x['mask']==4 and x['errors'][2] and i==next(t['i'] for t in bs if t['errors'][2]):
                chosen.append((p,i,'target'))
    assert len(chosen)==1
    # Remaining exact records are disjoint from 587/588. At the same block
    # index only, require 2 complete earlier known words and a measured lag.
    i=chosen[0][1]
    for f in sorted(root.glob('*/receiver')):
        if f.parent in used:continue
        try:l,z=ev.record(f.parent)
        except (ValueError,IndexError,TypeError,OSError):continue
        if l=='exact_complete' and len(z[1])>i:
            chosen.append((f.parent,i,'control'))
    out_rows=[];counts=Counter()
    for p,i,k in chosen:
        rec=json.loads((p/'receiver').read_text());ref=ev.base.bits((p/'reference').read_text())
        metas=[np.fromfile(p/f'stock.{j}',dtype='<f8',count=7) for j in range(i-2,i+1)]
        lag=int(metas[-1][1])
        if not lag or abs(lag)>28 or abs(lag)<4:
            counts[k+'_unavailable_lag']+=1;continue
        if not all(np.array_equal(np.fromfile(p/f'stock.{j}',dtype='<f8',count=127)[87:127],ref[j*40:(j+1)*40]) for j in range(i-2,i)):
            counts[k+'_prior_not_exact']+=1;continue
        with TemporaryDirectory(dir=out) as tmp:
            got,row=measure(out/'probe',Path(tmp),p/'audio',ref[(i-2)*40:i*40],i,lag)
        counts[k+'_run']+=1
        r0=rec[-1][0]
        if got!=[*r0[:5],r0[-1]]:counts[k+'_identity_mismatch']+=1;continue
        counts[k+'_match']+=1
        if any(z.get('measured')!=int(m[1]) for z,m in zip([*row['prior'],row['target']],metas)):
            counts[k+'_lag_mismatch']+=1;continue
        # The target is not distinct by private case ID; don't publish raw
        # per-control evidence, aggregate control rows separately.
        row['kind']=k;out_rows.append(row)
    return dict(counts=dict(counts),target=[x for x in out_rows if x['kind']=='target'],
                controls=dict(n=sum(x['kind']=='control' for x in out_rows),
                  support=sum(x['support'] for x in out_rows if x['kind']=='control'),
                  both_earlier_inactive=sum(all(y.get('active_any',1)==0 for y in x['prior']) for x in out_rows if x['kind']=='control'),
                  supported_target_inactive=sum(x['support'] and x['target'].get('active_any',1)==0 for x in out_rows if x['kind']=='control'),
                  supported_terminal_inactive=sum(x['support'] and max(x['target'].get('end',[2]))<=1 for x in out_rows if x['kind']=='control'),
                  supported_prior_active_terminal_inactive=sum(x['support'] and all(y.get('active_any',0)==40 for y in x['prior']) and max(x['target'].get('end',[2]))<=1 for x in out_rows if x['kind']=='control')))

def fresh(out,only_fade=False):
    # Two independent pairs of payload/noise; exactly shared single-path
    # signal and noise across strength arms. Fix delay 10 samples, SNR 0 dB
    # relative to active direct waveform. Not a tuned operating point.
    result=[]
    for seed in (5900101,5900102):
        rng=np.random.default_rng(seed)
        bits=rng.integers(0,2,240,dtype=np.uint8)
        # Avoid an accidental embedded marker; deterministic seeds.
        assert ''.join(map(str,bits)).find('01001011011001011010010110110010')<0
        with TemporaryDirectory(dir=out) as tmp:
            p=Path(tmp);f=p/'bits';f.write_text(''.join(map(str,bits)))
            subprocess.run([out/'probe','tx',f,p/'clean'],check=True)
            x=np.fromfile(p/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)),len(x))
            d=np.r_[np.zeros(10),x[:-10]]
            arms=[('strong',.65),('weak',.04),('missing',0.)]
            # Follow-up discriminator (frozen after static run): secondary
            # is strong in the two known blocks, attenuates at start of
            # block 2. Same matched direct path/noise/payload.
            start=len(x)-1920-7*5120+2*5120
            fade=.65*np.clip(1-(np.arange(len(x))-start)/128,0,1)
            arms=[('fade',fade)] if only_fade else arms+[('fade',fade)]
            for tag,amp in arms:
                audio=p/'audio';(x+amp*d+noise).tofile(audio)
                got,stats=measure(out/'probe',p,audio,bits[0:80],2,10)
                # Exact bytes compared only after trace, no truth used for
                # receiver or disputed word correlation.
                exact=(got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex())
                result.append(dict(seed=seed,arm=tag,acquired=bool(got[0]),exact=exact,**stats))
    return result
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);build(a.root.resolve(),out)
    print(json.dumps(dict(retained=archive(a.archive.resolve(),out),fresh=fresh(out)),indent=2),flush=True)
if __name__=='__main__':main()
