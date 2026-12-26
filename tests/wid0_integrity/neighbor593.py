# SPDX-License-Identifier: GPL-3.0-or-later
"""Native WID0 neighbor training provenance; no candidate admission.

Trace existing left/right sums and inactive training weights on native first
pass/refinement observations. An active-only shadow sign comparison is limited
to predeclared previously known full words; no truth or shadow scoring of
disputed target blocks. Receive output is unchanged. Private inputs stay local.
"""
import argparse,json,os,shutil,subprocess
from collections import Counter,defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import eligibility587 as ev
import boundary587 as b
import path590 as tx

PRE=r'''
#include <set>
#include <string>
inline std::set<long> words593;
'''
START=r'''
        const bool trace593=ip->input_bits==40 && std::getenv("SINDRI_NEIGHBOR593");
        const long bi593=(pos-in.start_sym)/(nsym*kWalshLen)-1;
        const bool shadow593=trace593 && words593.count(bi593);
        double cn593=0,cd593=0,excn593=0,excd593=0,uw593=0,tw593=0;
        double obs593=0, effective593=0, inactiveMass593=0,totalMass593=0;
        unsigned active593=0, extras593=0, anti593=0, both593=0;
        std::vector<double> shadowLL593(nbits);
        std::vector<double> rescored(nbits);
'''
INNER=r'''
            double m[4]{};
            double sh593[4]{};
            for (int o = 0; o < NF; ++o) {
                if (!used[i][o]) continue;
                cplx gain = 0;
                double observations = 0;
                cplx left593=0,right593=0,avail593=0;
                double lw593=0,rw593=0,aw593=0,am593=0,tm593=0,sw2593=0;
'''
APPEND=r'''
                    gain += weight * corr[j][o * 4 + d];
                    observations += weight;
                    if(trace593) {
                        cplx term=weight*corr[j][o*4+d];
                        if(j<i){left593+=term;lw593+=weight;}
                        else {right593+=term;rw593+=weight;}
                        tm593+=std::abs(term);
                        if(used[j][o]){avail593+=term;aw593+=weight;sw2593+=weight*weight;}
                        else am593+=std::abs(term);
                    }
'''
CHECK=r'''
                if (!observations) continue;
                if(trace593) {
                    if(std::abs(gain-left593-right593)>1e-10*std::max(1.,std::abs(gain)+std::abs(left593)+std::abs(right593)))std::abort();
                    if(std::abs(observations-lw593-rw593)>1e-12)std::abort();
                    ++active593;
                    // Use the actual weighted sums (not normalized side means).
                    double den=std::abs(left593)+std::abs(right593);
                    double cancel=std::max(0.,den-std::abs(gain));
                    if(lw593&&rw593&&den>0) {
                        cn593+=cancel;cd593+=den;
                        ++both593;
                        if(std::real(left593*std::conj(right593))<0)++anti593;
                        if(o!=R){excn593+=cancel;excd593+=den;}
                    }
                    if(o!=R){
                        ++extras593;uw593+=observations-aw593;tw593+=observations;
                        inactiveMass593+=am593;totalMass593+=tm593;
                    }
                    obs593+=aw593;
                    if(sw2593>0)effective593+=aw593*aw593/sw2593;
                    if(shadow593 && aw593>0)for(int d=0;d<4;++d)
                        sh593[d]+=std::real(corr[i][o*4+d]*std::conj(avail593))/aw593;
                }
                for (int d = 0; d < 4; ++d)
                    m[d] += std::real(corr[i][o * 4 + d] * std::conj(gain)) / observations;
'''
END=r'''
            rescored[2 * i] = std::max(m[0], m[1]) - std::max(m[2], m[3]);
            rescored[2 * i + 1] = std::max(m[0], m[2]) - std::max(m[1], m[3]);
            if(shadow593) {
                shadowLL593[2*i]=std::max(sh593[0],sh593[1])-std::max(sh593[2],sh593[3]);
                shadowLL593[2*i+1]=std::max(sh593[0],sh593[2])-std::max(sh593[1],sh593[3]);
            }
        }
        if(trace593){
            std::fprintf(stderr,"N593 %ld %u %u %u %u %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
                bi593,active593,extras593,both593,anti593,cn593,cd593,excn593,excd593,uw593,tw593,inactiveMass593,totalMass593,obs593,effective593);
            if(shadow593) {
                std::fprintf(stderr,"S593 %ld ",bi593);
                for(double x:rescored)std::fputc(x>0?'0':x<0?'1':'x',stderr);
                std::fputc(' ',stderr);
                for(double x:shadowLL593)std::fputc(x>0?'0':x<0?'1':'x',stderr);
                std::fputc('\n',stderr);
            }
        }
'''
# Return true interleaved FEC bits of a synthetic known 40-bit word; uses
# native TX definition (not independent transmitter), separate subprocess.
ENC=r'''
if(argc==3&&std::string(argv[1])=="code") {
    std::string s=argv[2];
    if(s.size()!=40||s.find_first_not_of("01")!=std::string::npos)return 4;
    auto ip=interleaver_params(0,1);auto code=ConvCode::make(false);
    int word[80]{};
    for(int j=0;j<40;++j){int h=0;for(int k=1;k<=6;++k)h|=(s[(j+6-k)%40]-'0')<<(k-1);
        int pair=code.out(h,s[(j+6)%40]-'0');
        word[(2*j*ip->increment)%80]=pair&1;
        word[((2*j+1)*ip->increment)%80]=(pair>>1)&1;}
    for(int x:word)std::fputc('0'+x,stdout);std::puts("");return 0;
}
'''
def build(root,out):
    dst=out/'source'
    shutil.copytree(root/'third_party/m110-modem/src/m110d',dst/'m110d')
    f=dst/'m110d/appd_walsh.h';s=f.read_text()
    s=b.once(s,'        std::vector<double> rescored(nbits);',START)
    s=b.once(s,'''            double m[4]{};
            for (int o = 0; o < NF; ++o) {
                if (!used[i][o]) continue;
                cplx gain = 0;
                double observations = 0;''',INNER)
    s=b.once(s,'''                    gain += weight * corr[j][o * 4 + d];
                    observations += weight;''',APPEND)
    s=b.once(s,'''                if (!observations) continue;
                for (int d = 0; d < 4; ++d)
                    m[d] += std::real(corr[i][o * 4 + d] * std::conj(gain)) / observations;''',CHECK)
    s=b.once(s,'''            rescored[2 * i] = std::max(m[0], m[1]) - std::max(m[2], m[3]);
            rescored[2 * i + 1] = std::max(m[0], m[2]) - std::max(m[1], m[3]);
        }''',END)
    s=b.once(s,'        // Deep fades can leave a valid Short block boundary while corrupting',r'''        if(trace593) {
            std::fprintf(stderr,"V593 %ld ",bi593);
            for(int i=0;i<40;++i)std::fputc('0'+v[(i+34)%40],stderr);
            std::fputc(' ',stderr);
            for(int i=0;i<40;++i)std::fputc('0'+refined[(i+34)%40],stderr);
            std::fputc('\n',stderr);
        }
        // Deep fades can leave a valid Short block boundary while corrupting''')
    f.write_text(PRE+s)
    cpp=b.once(b.CPP,'int main(int argc,char**argv) {',tx.TX+r'''
int main(int argc,char**argv) {
  if(argc==4&&std::string(argv[1])=="tx") {
    std::ifstream f(argv[2]);std::string s;f>>s;std::vector<int> bits;
    for(char c:s){if(c!='0'&&c!='1')return 4;bits.push_back(c-'0');}
    auto x=tx590(bits);std::ofstream o(argv[3],std::ios::binary);
    o.write(reinterpret_cast<const char*>(x.data()),x.size()*sizeof(double));return !o;
  }
'''+ENC+r'''
  if(const char* p=std::getenv("SINDRI_NEIGHBOR593")){
    std::ifstream f(p);long i;while(f>>i)words593.insert(i);
  }
''')
    (dst/'probe.cpp').write_text(cpp)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread',
        '-DM110D_WALSH_FING_THR=2.0','-I'+str(dst),str(dst/'probe.cpp'),'-o',str(out/'probe')],check=True)

def ratio(n,d):
    return None if d==0 else n/d

def parse(stderr):
    data={};shadow={};states={}
    for line in stderr.splitlines():
        t=line.split()
        if t[0:1]==['N593']:
            assert len(t)==16,len(t)
            i,act,ext,both,anti=map(int,t[1:6]);cn,cd,ec,ed,uw,tw,im,tm,obs,eff=map(float,t[6:])
            assert i not in data and act>=40 and ext==act-40
            assert -1e-12<=uw<=tw+1e-12 and 0<=anti<=both
            data[i]=dict(active=act,extra=ext,anti=ratio(anti,both),cancel=ratio(cn,cd),extra_cancel=ratio(ec,ed),
                    inactive_weight=ratio(uw,tw),inactive_mass=ratio(im,tm),effective=eff/act,observations=obs/act)
        elif t[0:1]==['V593']:
            assert len(t)==4 and all(len(x)==40 for x in t[2:])
            i=int(t[1]);assert i not in states
            states[i]=t[2:]
        elif t[0:1]==['S593']:
            assert len(t)==4 and all(len(x)==80 for x in t[2:])
            i=int(t[1]);assert i not in shadow
            shadow[i]=t[2:]
    return data,shadow,states

def measure(exe,audio,known,out):
    with TemporaryDirectory(dir=out) as temp:
        f=Path(temp)/'indices';f.write_text(' '.join(map(str,known)))
        env=dict(os.environ);env.pop('SINDRI_NEIGHBOR593',None)
        p=subprocess.run([exe,audio],env=env,check=True,capture_output=True,text=True)
        env['SINDRI_NEIGHBOR593']=str(f)
        q=subprocess.run([exe,audio],env=env,check=True,capture_output=True,text=True)
        assert p.stdout==q.stdout
        a,s,v=parse(q.stderr)
        assert set(s)<=set(known)
        return b.parse_result(p.stdout),a,s,v

def score(exe,known,shadow):
    ref=subprocess.check_output([exe,'code',''.join(map(str,known))],text=True).strip()
    assert len(ref)==80
    err=[sum(x!=y for x,y in zip(ref,arm)) for arm in shadow]
    return dict(native=err[0],active_only=err[1],
                gains=sum(x!=z and y==z for x,y,z in zip(*shadow,ref)),
                losses=sum(x==z and y!=z for x,y,z in zip(*shadow,ref)))
def flag(q):
    # Fixed sufficient separation screen: >= 1/4 normalized cancellation
    # or >= 1/4 inactive extra-finger triangular training weight.
    return bool(q['cancel'] is not None and q['cancel']>=.25 or
                q['inactive_weight'] is not None and q['inactive_weight']>=.25)

def archive(root,out):
    units=[]
    for f in sorted(root.glob('*/receiver')):
        try:l,r=ev.record(f.parent)
        except (OSError,ValueError,IndexError,TypeError):continue
        if r:units.append((f.parent,l,*r))
    shared={g for _,l,g,_ in units if l=='exact_complete'}&{g for _,l,g,_ in units if l=='wrong_complete'}
    result=defaultdict(list);cover=Counter();knownrows=[]
    for p,l,g,bs in units:
        if g not in shared:continue
        target={x['i']:('harm' if x['errors'][1]>x['errors'][0] else 'benefit')
                for x in bs if x['errors'][1]!=x['errors'][0]}
        if not target:continue
        ref=ev.base.bits((p/'reference').read_text())
        # Only strictly preceding known, first-pass-exact full words and
        # never any divergent target word in this waveform, even if preceding
        # another target. Reference only labels allowed indices at the hook.
        known={j for i in target for j in (i-2,i-1)
               if j>=0 and j not in target and (j+1)*40<=len(ref)
               and bs[j]['errors'][0]==0}
        got,a,s,v=measure(out/'probe',p/'audio',known,out)
        r=json.loads((p/'receiver').read_text())[-1][0]
        cover['waveforms']+=1
        if got!=[*r[:5],r[-1]]:cover['identity_mismatch']+=1;continue
        cover['archive_match']+=1
        # Confirm first pass and refined native bit words, not just final output.
        # Trace archive retains post-EOM padding; compare only available blocks.
        for i in set(target)|set(known):
            old=np.fromfile(p/f'stock.{i}',dtype='<f8',count=127)[7:87].astype(np.uint8).reshape(2,40)
            if i not in v:cover['state_missing']+=1;continue
            if any(''.join(map(str,bits))!=arm for bits,arm in zip(old,v[i])):
                cover['state_mismatch']+=1
            else:cover['state_match']+=1
        if cover['state_missing'] or cover['state_mismatch']:raise ValueError('archive state provenance mismatch')
        for i,k in target.items():
            name=l+'_'+k
            cover[name+'_requested']+=1
            if i not in a:cover[name+'_missing']+=1;continue
            q=a[i];q['flag']=flag(q)
            q['errors']=bs[i]['errors']
            # Earlier-only alert uses BOTH immediate prior observed metrics,
            # irrespective of known availability. Separately record known-only.
            q['prior_flag']=any(flag(a[j]) for j in (i-2,i-1)) if i>=2 and all(j in a for j in (i-2,i-1)) else None
            q['known_prior_flag']=any(flag(a[j]) for j in (i-2,i-1)) if all(j in known and j in a for j in (i-2,i-1)) else None
            result[name].append(q)
        for j in sorted(known):
            if j not in s:cover['known_missing']+=1;continue
            knownrows.append(score(out/'probe',ref[40*j:40*(j+1)],s[j]))
    # Report only anonymous aggregate per class, not private per-case rows.
    outstat={}
    for k,rs in result.items():
        d=dict(n=len(rs),flag=sum(x['flag'] for x in rs),prior_seen=sum(x['prior_flag'] is not None for x in rs),
               prior_alert=sum(x['prior_flag'] is True for x in rs),known_prior_seen=sum(x['known_prior_flag'] is not None for x in rs),
               known_prior_alert=sum(x['known_prior_flag'] is True for x in rs),errors=np.sum([x['errors'] for x in rs],axis=0).tolist())
        for col in ['active','extra','cancel','extra_cancel','inactive_weight','inactive_mass','effective','observations','anti']:
            vals=[x[col] for x in rs if x[col] is not None]
            d[col]=dict(n=len(vals),min=min(vals),median=float(np.median(vals)),max=max(vals)) if vals else dict(n=0)
        outstat[k]=d
    return dict(coverage=dict(cover),classes=outstat,known=dict(n=len(knownrows),**{k:sum(x[k] for x in knownrows) for k in ('native','active_only','gains','losses')},
               words_improved=sum(x['active_only']<x['native'] for x in knownrows),words_regressed=sum(x['active_only']>x['native'] for x in knownrows)))

def fresh(out):
    rows=[]
    for seed in (5930101,5930102):
        rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as tmp:
            p=Path(tmp);(p/'bits').write_text(''.join(map(str,bits)))
            subprocess.run([out/'probe','tx',p/'bits',p/'clean'],check=True)
            x=np.fromfile(p/'clean',dtype=np.float64)
            # Match exact direct waveform and noise at fixed -3 dB relative
            # to active direct waveform unfiltered noise power.
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**.3),len(x))
            d=np.r_[np.zeros(10),x[:-10]]
            start=len(x)-1920-7*5120
            flip=.65*np.where(np.arange(len(x))<start+2560,1.,-1.)
            for tag,signal in [('strong',x+.65*d),('weak',x+.04*d),('flip',x+flip*d),('null',np.zeros_like(x))]:
                audio=p/'audio';(signal+noise).tofile(audio)
                # Known first two full payload words only. No truth sent.
                known=[] if tag=='null' else [0,1]
                got,a,s,v=measure(out/'probe',audio,known,out)
                exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex()
                row=dict(seed=seed,arm=tag,acquired=bool(got[0]),eom=bool(got[2]),exact=exact,words=[])
                for j in known:
                    if j not in a or j not in s:
                        row['words'].append(dict(block=j,missing=True));continue
                    q=a[j];row['words'].append(dict(block=j,flag=flag(q),**q,**score(out/'probe',bits[40*j:40*(j+1)],s[j])))
                rows.append(row)
    return rows

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--archive',type=Path);ap.add_argument('--phase',choices=('fresh','archive'),required=True)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (out/'probe').exists():build(a.root.resolve(),out)
    if a.phase=='fresh':print(json.dumps(fresh(out),indent=2))
    else:
        if not a.archive:ap.error('--archive required')
        print(json.dumps(archive(a.archive.resolve(),out),indent=2))
if __name__=='__main__':main()
