# SPDX-License-Identifier: GPL-3.0-or-later
"""Adjacent WID 0 decoded-block vs continuous loop-state provenance.
Archive: native trace-only, no alternate scoring of disputed words.
Fresh synthetic twins: independently known second word, identical waveform
there; transplant the paired undisturbed *front-end state only* at that word
as an oracle diagnostic (not an available receiver policy). No gate change.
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
#include <fstream>
#include <iomanip>
#include <cstdint>
#include <cstring>
#include <iostream>
'''
START=r'''
        const bool trace595=ip->input_bits==40 && std::getenv("SINDRI_CARRY595");
        const bool fresh595=trace595 && std::getenv("SINDRI_CARRY_FRESH595");
        const long bi595=(pos-in.start_sym)/(nsym*kWalshLen);
        auto emit595=[&](char tag) {
            if(!trace595)return;
            std::fprintf(stderr,"C595%c %ld %ld %.17g %d %zu %d %d %.17g %.17g %.17g %.17g",
                tag,bi595,in.start_sym,in.clock_ratio,in.sps,pending.size(),int(recovery_delay_measured),recovery_delay,
                h.real(),h.imag(),wr,tau);
            for(int z=0;z<NF;++z)std::fprintf(stderr," %.17g %.17g %.17g",g[z].real(),g[z].imag(),pw[z]);
            std::fputc('\n',stderr);
        };
        emit595('B');
        if(fresh595 && bi595==1) {
            if(const char* file=std::getenv("SINDRI_CARRY_IMPORT595")) {
                std::ifstream src(file);
                long index,start;double ratio,re,im;int sps,meas,del;size_t pen;
                if(!(src>>index>>start>>ratio>>sps>>pen>>meas>>del>>re>>im>>wr>>tau)||index!=1||
                    start!=in.start_sym||ratio!=in.clock_ratio||sps!=in.sps||pen!=0||!pending.empty())std::abort();
                h={re,im};
                for(int z=0;z<NF;++z) {
                    if(!(src>>re>>im>>pw[z]))std::abort();
                    g[z]={re,im};
                }
                emit595('I');
            }
            if(const char* fault=std::getenv("SINDRI_CARRY_FAULT595")) {
                if(!std::strcmp(fault,"plus-chip"))tau+=in.sps;
                else if(!std::strcmp(fault,"minus-chip"))tau-=in.sps;
                else if(!std::strcmp(fault,"plus-phase")||!std::strcmp(fault,"minus-phase")) {
                    const cplx rot=std::polar(1.0,!std::strcmp(fault,"plus-phase")?M_PI/2:-M_PI/2);
                    h*=rot;for(auto& gg:g)gg*=rot;
                } else std::abort();
                emit595('I');
            }
            // Finger-wide fixed-coordinate observation, independent of
            // transplanted loop state. The target waveform is synthetic.
            uint64_t hash=14695981039346656037ull;
            for(int j=-R;j<nsym*kWalshLen+R;++j) {
                cplx value=in.sample(double(pos+j),0.);
                for(double v:{value.real(),value.imag()}) {
                    uint64_t word;std::memcpy(&word,&v,8);
                    hash^=word;hash*=1099511628211ull;
                }
            }
            std::fprintf(stderr,"X595 %ld %016llx\n",bi595,(unsigned long long)hash);
        }
        std::vector<double> blk(nbits), evidence(nbits);
'''
SYMBOL=r'''
            if(trace595) {
                unsigned extra=0;
                for(int o=0;o<NF;++o)extra+=o!=R&&used[i][o];
                std::fprintf(stderr,"S595 %ld %d %.17g %.17g %.17g %u\n",
                    bi595,i,pe,wr*kWalshLen,tau,extra);
            }
            const double a0 = std::real(cm[0]), a1 = std::real(cm[1]);
'''
FRONT=r'''
        emit595('L');
        bq /= nsym;
'''
MID=r'''
        const auto middle595=refined;
        // Deep fades can leave a valid Short block boundary while corrupting
'''
END=r'''
        emit595('E');
        if(trace595) {
            std::fprintf(stderr,"R595 %ld %.17g %d ",bi595,bq,alt_wins);
            const std::vector<int>* ptr595[]={&v,&middle595,&refined};
            for(const auto* q:ptr595) {
                for(int i=0;i<40;++i)std::fputc('0'+q->at((i+34)%40),stderr);
                std::fputc(' ',stderr);
            }
            std::fputc('\n',stderr);
        }
        if (weak_block && v != refined) break;
'''

def build(root,out):
    dst=out/'source'
    shutil.copytree(root/'third_party/m110-modem/src/m110d',dst/'m110d')
    f=dst/'m110d/appd_walsh.h';s=f.read_text()
    for old,new in (
        ('        std::vector<double> blk(nbits), evidence(nbits);',START),
        ('            const double a0 = std::real(cm[0]), a1 = std::real(cm[1]);',SYMBOL),
        ('        bq /= nsym;',FRONT),
        ('        // Deep fades can leave a valid Short block boundary while corrupting',MID),
        ('        if (weak_block && v != refined) break;',END)):
        s=b.once(s,old,new)
    (f).write_text(PRE+s)
    cpp=b.once(b.CPP,'int main(int argc,char**argv) {',tx.TX+r'''
int main(int argc,char**argv) {
  if(argc==4&&std::string(argv[1])=="tx") {
    std::ifstream f(argv[2]);std::string s;f>>s;std::vector<int> bits;
    for(char c:s){if(c!='0'&&c!='1')return 4;bits.push_back(c-'0');}
    auto x=tx590(bits);std::ofstream o(argv[3],std::ios::binary);
    o.write(reinterpret_cast<const char*>(x.data()),x.size()*sizeof(double));return !o;
  }
''')
    (dst/'probe.cpp').write_text(cpp)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0',
                    '-I'+str(dst),str(dst/'probe.cpp'),'-o',str(out/'probe')],check=True)

def parse(s):
    state={};symbols=defaultdict(dict);words={};hashes={}
    for line in s.splitlines():
        t=line.split()
        if not t:continue
        if t[0] in ('C595B','C595I','C595L','C595E'):
            block=int(t[1]);tag=t[0][-1];key=(block,tag)
            assert key not in state and len(t)==57,(key,len(t))
            state[key]=t[1:]
        elif t[0]=='S595':
            i,j=map(int,t[1:3]);assert j not in symbols[i]
            symbols[i][j]=list(map(float,t[3:]))
        elif t[0]=='R595':
            i=int(t[1]);assert i not in words
            words[i]=dict(q=float(t[2]),alt=int(t[3]),bits=t[4:])
            assert len(t)==7 and all(len(x)==40 for x in t[4:])
        elif t[0]=='X595':hashes[int(t[1])]=t[2]
    for i,val in symbols.items():
        assert len(val)==40 and set(val)==set(range(40))
        # E includes possible change to recovery_delay metadata but the
        # continuous front-end vector is h/wr/tau/g/pw, exactly unchanged.
        if (i,'E') in state:assert state[i,'L'][7:]==state[i,'E'][7:]
        if (i+1,'B') in state:assert state[i+1,'B'][7:]==state[i,'L'][7:]
    return state,symbols,words,hashes

def measure(exe,audio,fresh=False,restore=None,fault=None):
    env=dict(os.environ)
    for x in ('SINDRI_CARRY595','SINDRI_CARRY_FRESH595','SINDRI_CARRY_IMPORT595','SINDRI_CARRY_FAULT595'):env.pop(x,None)
    if restore is None and fault is None:
        p=subprocess.run([exe,audio],env=env,check=True,capture_output=True,text=True)
    env['SINDRI_CARRY595']='1'
    if fresh:env['SINDRI_CARRY_FRESH595']='1'
    if restore is not None:env['SINDRI_CARRY_IMPORT595']=str(restore)
    if fault is not None:env['SINDRI_CARRY_FAULT595']=fault
    q=subprocess.run([exe,audio],env=env,check=True,capture_output=True,text=True)
    if restore is None and fault is None:assert p.stdout==q.stdout
    return b.parse_result(q.stdout),parse(q.stderr)

def metric(state,symbols,i):
    a=np.asarray([symbols[i][j]for j in range(40)])
    # Frozen sufficient previous-state warning, tail eight only. Phase
    # innovation in radians, timing span in units of the known chip interval.
    prev=a[-8:];sps=float(state[i,'B'][3])
    tail_phase=float(np.median(np.abs(prev[:,0])))
    tail_timing=float(np.ptp(prev[:,2])/sps)
    return dict(tail_phase=tail_phase,tail_timing=tail_timing,
                warning=tail_phase>=np.pi/3 or tail_timing>=.5,
                head_phase=float(np.median(np.abs(a[:8,0]))),
                head_timing=float(np.ptp(a[:8,2])/sps),
                head_extra=float(np.mean(a[:8,3])),
                tail_extra=float(np.mean(a[-8:,3])),
                entry_rate=float(state[i,'B'][9])*32,
                entry_timing=float(state[i,'B'][10])/sps)

def archive(root,out):
    rows=[]
    for p in sorted(root.glob('*/receiver')):
        try:l,r=ev.record(p.parent)
        except (OSError,ValueError,IndexError,TypeError):continue
        if r:rows.append((p.parent,l,*r))
    targets=[]
    for p,l,g,bs in rows:
        if l!='wrong_complete':continue
        for i in range(1,len(bs)):
            if bs[i-1]['errors'][2] and bs[i]['errors'][2]:
                targets.append((p,g,i))
    selection=defaultdict(set)
    for p,g,i in targets:
        selection[p].add(('wrong',i))
        for p0,l,g0,bs in rows:
            if l=='exact_complete' and g0==g and i<len(bs):
                selection[p0].add(('exact',i))
    cover=Counter();result=defaultdict(list)
    for p,pairs in selection.items():
        got,(st,sy,words,_)=measure(out/'probe',p/'audio')
        old=json.loads((p/'receiver').read_text())[-1][0]
        assert got==[*old[:5],old[-1]]
        cover['waveforms']+=1
        for tag,i in sorted(pairs):
            for j in (i-1,i):
                old=np.fromfile(p/f'stock.{j}',dtype='<f8',count=127)[7:].astype(np.uint8).reshape(3,40)
                assert words[j]['bits']==[''.join(map(str,z)) for z in old]
                cover['state_words']+=1
            result[tag].append(dict(prior=metric(st,sy,i-1),current=metric(st,sy,i)))
    # Only anonymous aggregate ranges by class. No private IDs/state/raw bits.
    outrow={}
    for tag,rs in result.items():
        row={'n':len(rs)}
        for side in ('prior','current'):
            row[side]={}
            for key in rs[0][side]:
                vals=[x[side][key]for x in rs]
                row[side][key]=sum(vals) if key=='warning' else [min(vals),float(np.median(vals)),max(vals)]
        outrow[tag]=row
    return dict(coverage=dict(cover),class_summary=outrow)

def errors(words,bits,j):
    if j not in words:return None
    ref=''.join(map(str,bits[40*j:40*(j+1)]))
    return [sum(x!=y for x,y in zip(q,ref)) for q in words[j]['bits']]

def fresh(out):
    rows=[]
    for seed in (5950101,5950102):
        rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as d:
            p=Path(d);(p/'bits').write_text(''.join(map(str,bits)))
            subprocess.run([out/'probe','tx',p/'bits',p/'clean'],check=True)
            x=np.fromfile(p/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**.3),len(x))
            delay=np.r_[np.zeros(10),x[:-10]]
            base=x+.55*delay
            start=len(x)-1920-7*5120
            # Modify only tail of the first word, ending 256 samples before
            # the next word. More than RX matched-filter span + RAKE guard.
            sl=slice(start+28*128,start+38*128)
            for arm in ('base','fade','flip','null'):
                y=base.copy()
                if arm=='fade':y[sl]*=.08
                elif arm=='flip':y[sl]*=-1
                elif arm=='null':y[:]=0
                a=p/'audio';(y+noise).tofile(a)
                got,(st,sy,words,hsh)=measure(out/'probe',a,True)
                r=dict(seed=seed,arm=arm,acquired=bool(got[0]),eom=bool(got[2]),
                       exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                       error0=errors(words,bits,0),error1=errors(words,bits,1))
                if arm=='base':
                    assert 1 in hsh and st[1,'B'][4]=='0'
                    (p/'state').write_text(' '.join(st[1,'B']))
                    native_hash=hsh[1]
                    initial=st[1,'B'][7:]
                elif arm!='null' and 1 in hsh:
                    r['same_fixed_input']=hsh[1]==native_hash
                    r['same_carry']=st[1,'B'][7:]==initial
                    if r['same_fixed_input'] and st[1,'B'][4]=='0':
                        gp,(sp,_,wp,xp)=measure(out/'probe',a,True,p/'state')
                        assert xp[1]==native_hash and sp[1,'I'][7:]==initial
                        r['transplant_error1']=errors(wp,bits,1)
                        r['prior_unchanged']=errors(wp,bits,0)==r['error0']
                        assert r['prior_unchanged']
                        r['transplant_exact']=gp[:4]==[1,1,1,len(bits)] and gp[-1]==np.packbits(bits).tobytes().hex()
                if 0 in sy:r['prior']=metric(st,sy,0)
                if 1 in sy:r['current']=metric(st,sy,1)
                rows.append(r)
    return rows

def stress(out):
    # Distinct public seeds and two predeclared noise strengths. No selection
    # by previous-case outcomes. Perturb one continuous state coordinate at
    # the same clean, observed boundary, not any decoded bits or channel data.
    rows=[]
    for seed,snr in ((5960101,-6),(5960102,-12),(5960103,-6),(5960104,-12)):
        rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as d:
            p=Path(d);(p/'bits').write_text(''.join(map(str,bits)))
            subprocess.run([out/'probe','tx',p/'bits',p/'clean'],check=True)
            x=np.fromfile(p/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
            a=p/'audio';(x+.55*np.r_[np.zeros(10),x[:-10]]+noise).tofile(a)
            base=None
            for arm in ('base','plus-chip','minus-chip','plus-phase','minus-phase'):
                got,(st,sy,w,hs)=measure(out/'probe',a,True,fault=None if arm=='base' else arm)
                row=dict(seed=seed,snr=snr,arm=arm,acquired=bool(got[0]),eom=bool(got[2]),bits=got[3],
                    exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                    error0=errors(w,bits,0),error1=errors(w,bits,1),error2=errors(w,bits,2))
                if arm=='base':
                    base=(st.get((1,'B')),hs.get(1),row['error0'])
                elif 1 in hs:
                    assert st[1,'B']==base[0] and hs[1]==base[1] and row['error0']==base[2]
                    row['same_entry_input_and_prior']=True
                rows.append(row)
            (noise).tofile(a);got,_=measure(out/'probe',a,True)
            rows.append(dict(seed=seed,snr=snr,arm='null',acquired=bool(got[0]),eom=bool(got[2]),
                bits=got[3],exact=False))
    return rows

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--archive',type=Path);ap.add_argument('--phase',choices=('fresh','archive','stress'),required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if not(o/'probe').exists():build(a.root.resolve(),o)
    if a.phase=='fresh':print(json.dumps(fresh(o),indent=2))
    elif a.phase=='stress':print(json.dumps(stress(o),indent=2))
    else:
        if a.archive is None:ap.error('--archive required')
        print(json.dumps(archive(a.archive.resolve(),o),indent=2))
if __name__=='__main__':main()
