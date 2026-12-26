# SPDX-License-Identifier: GPL-3.0-or-later
"""599: WID0 same-state timing curvature and known synthetic dibit validation.
Read-only RX trace. Real rendered timing/phase disturbances; no RX state
fault, truth in receiver, target-word ranking, or threshold change.
"""
import argparse,json,os,shutil,subprocess,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict,Counter
import numpy as np
from scipy.signal import hilbert
from scipy.ndimage import map_coordinates
import carry595 as prev
import boundary587 as b

SEEDS=((5990101,-6),(5990102,-12),(5990103,-6),(5990104,-12))
ARMS=('base','step+','step-','drift+','drift-','phase+','phase-','null')
def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out)
    src=out/'source'; f=src/'m110d/appd_walsh.h'
    s=b.once(f.read_text(),'            // carrier loop update, then predict the gain at the next symbol centre',
        '            const double t599=tau,w599=wr;\n            // carrier loop update, then predict the gain at the next symbol centre')
    s=b.once(s,'                tau += kTimA * x;',r'''
                if(trace595&&std::getenv("SINDRI_TIMING599")) {
                    cplx lp[4],rp[4],cp[4];
                    // Pre/pre/pre comparison (native decision state).
                    walsh_corr(in,pos+(long)i*kWalshLen,off,alt,lp,nullptr,w599,t599-dl);
                    walsh_corr(in,pos+(long)i*kWalshLen,off,alt,rp,nullptr,w599,t599+dl);
                    // Post-frequency centre, same tau as native (for all post-wr triplet).
                    walsh_corr(in,pos+(long)i*kWalshLen,off,alt,cp,nullptr,wr,t599);
                    std::fprintf(stderr,"T599 %ld %d %d %d %.17g %.17g %.17g %.17g %.17g",
                       bi595,i,dn,dh,t599,w599,wr,dl,x);
                    // All four hypotheses; truth comparison only after decode.
                    for(int d=0;d<4;++d)
                      for(double z:{std::abs(lp[d]),std::abs(acc[d]),std::abs(rp[d]),std::abs(al[d]),std::abs(cp[d]),std::abs(ar[d])})
                        std::fprintf(stderr," %.17g",z);
                    std::fputc('\n',stderr);
                }
                tau += kTimA * x;''')
    f.write_text(s)
    # Independent known dibits from public fixture transmitter only. RX
    # never reads this record, file, env reference or payload truth.
    f=src/'probe.cpp'
    s=b.once(f.read_text(),'        for(int i=0;i<40;++i)for(int j=0;j<32;++j)',r'''
        if(std::getenv("SINDRI_TX599")) {
            std::fprintf(stderr,"TX599 %zu ",block/40);
            for(int i=0;i<40;++i)std::fputc('0'+2*word[2*i]+word[2*i+1],stderr);
            std::fputc('\n',stderr);
        }
        for(int i=0;i<40;++i)for(int j=0;j<32;++j)''')
    f.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0',
                    '-I'+str(src),str(f),'-o',str(out/'probe')],check=True)

def triplet(l,c,r):
    den=l-2*c+r
    x=float(np.clip(.5*(l-r)/den,-1,1)) if den<0 else 0.
    curvature=(2*c-l-r)/max(l+c+r,1e-300)
    return x,curvature

def render(x,start,arm):
    if arm=='base':return x.copy()
    if arm=='null':return np.zeros_like(x)
    # Start two symbols into target word, past native prior RAKE/filter
    # support. Taper off over 8 symbols after the word. ±0.9 chip (3.6
    # samples at 9600 Hz), 1-symbol step or 24-symbol drift.
    ii=np.arange(len(x),dtype=float)
    begin=start+2*128
    rise=(24 if arm.startswith('drift') else 1)*128
    end=start+40*128
    a=np.clip((ii-begin)/rise,0,1)
    e=np.clip((ii-end)/(8*128),0,1)
    # raised-cosine edges; "drift" is gradual ramp, not steady ppm.
    env=.5*(1-np.cos(np.pi*a))*.5*(1+np.cos(np.pi*e))
    delta=(3.6 if arm.endswith('+') else -3.6)*env
    idx=np.flatnonzero(env)
    h=hilbert(x);y=x.copy()
    if arm.startswith('phase'):
        # Matched carrier rotation of a time-delayed narrowband signal,
        # without moving its complex envelope.
        y[idx]=(h[idx]*np.exp(-2j*np.pi*1800*delta[idx]/9600)).real
    else:
        coords=(ii[idx]-delta[idx])[None,:]
        z=map_coordinates(h.real,coords,order=3,mode='constant')+1j*map_coordinates(h.imag,coords,order=3,mode='constant')
        # Remove pure carrier delay term to isolate envelope timing.
        y[idx]=(z*np.exp(2j*np.pi*1800*delta[idx]/9600)).real
    assert np.array_equal(y[:begin],x[:begin])
    return y

def run(out):
    data=[]
    if (out/'observations.jsonl').exists():raise FileExistsError(out/'observations.jsonl')
    for seed,snr in SEEDS:
        rng=np.random.default_rng(seed)
        bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as tmp:
            d=Path(tmp);(d/'bits').write_text(''.join(map(str,bits)))
            env=dict(os.environ,SINDRI_TX599='1')
            q=subprocess.run([out/'probe','tx',d/'bits',d/'clean'],env=env,check=True,capture_output=True,text=True)
            known={int(v[1]):v[2] for l in q.stderr.splitlines() if (v:=l.split()) and v[0]=='TX599'}
            assert len(known)==7 and all(len(s)==40 for s in known.values())
            x=np.fromfile(d/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
            base=x+.55*np.r_[np.zeros(10),x[:-10]]
            start=len(x)-1920-6*5120  # second of seven 40-bit words
            entry=None
            for arm in ARMS:
                y=render(base,start,arm)+noise
                f=d/'audio';y.tofile(f)
                env=dict(os.environ)
                for k in ('SINDRI_CARRY595','SINDRI_CARRY_FRESH595','SINDRI_CARRY_FAULT595','SINDRI_CARRY_IMPORT595','SINDRI_TIMING599','SINDRI_TX599'):
                    env.pop(k,None)
                a=subprocess.run([out/'probe',f],env=env,check=True,capture_output=True,text=True)
                env.update(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1',SINDRI_TIMING599='1')
                q=subprocess.run([out/'probe',f],env=env,check=True,capture_output=True,text=True)
                assert a.stdout==q.stdout
                st,sy,words,hs=prev.parse(q.stderr);got=b.parse_result(q.stdout)
                tr=defaultdict(dict)
                for l in q.stderr.splitlines():
                    z=l.split()
                    if not z or z[0]!='T599':continue
                    bi,i,dn,dh=map(int,z[1:5]);tau,w0,w1,dl,native=map(float,z[5:10])
                    v=np.array(list(map(float,z[10:]))).reshape(4,6)
                    pre=triplet(*v[dn,:3]);post=triplet(*v[dn,3:]);mixed=triplet(v[dn,3],v[dn,1],v[dn,5])
                    assert abs(mixed[0]*dl-native)<1e-10
                    if bi not in known or arm=='null':continue
                    ref=int(known[bi][i]);kt=triplet(*v[ref,:3])
                    # Frozen native warning at symbol level. Magnitude
                    # of parabolic vertex >= .8 sample radius OR nonconcave.
                    tr[bi][i]=dict(dn=dn,dh=dh,ref=ref,pre=pre,post=post,mixed=mixed,known=kt,
                                   warn=abs(mixed[0])>=.8 or mixed[1]<=0,
                                   known_warn=abs(kt[0])>=.8 or kt[1]<=0,
                                   tau=tau,dl=dl,dw=w1-w0)
                er=[prev.errors(words,bits,i) for i in range(3)]
                row=dict(seed=seed,snr=snr,arm=arm,acquired=bool(got[0]),eom=bool(got[2]),bits=got[3],
                         exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                         errors=er,trace_identity=True)
                if arm=='base':entry=(st.get((1,'B')),er[0],hs.get(1))
                elif arm!='null':
                    row['prior_state_equal']=st.get((1,'B'))==entry[0] and er[0]==entry[1] and entry[0] is not None
                    # Full target fingerprint may differ: this is physical rendering.
                    row['changed_target_input']=hs.get(1)!=entry[2] and hs.get(1) is not None
                if 1 in tr:
                    assert len(tr[1])==40
                    # Fixed early target window: symbols 2..9 (after perturb
                    # starts), and entire target word separate. No tuning.
                    for name,indices in [('early',range(2,10)),('word',range(40))]:
                        z=[tr[1][i] for i in indices]
                        if name=='early':
                            row['warn']=sum(v['warn'] for v in z)>=4
                            row['known_warn']=sum(v['known_warn'] for v in z)>=4
                        row[name]=dict(n=len(z),native_wrong=sum(v['dn']!=v['ref'] for v in z),
                            combined_wrong=sum(v['dh']!=v['ref'] for v in z),
                            bad=sum(v['warn'] for v in z),known_bad=sum(v['known_warn'] for v in z),
                            curv_flip=sum((v['pre'][1]>0)!=(v['mixed'][1]>0) for v in z),
                            post_flip=sum((v['post'][1]>0)!=(v['mixed'][1]>0) for v in z),
                            vertex_error=float(np.mean([abs(v['pre'][0]-v['mixed'][0]) for v in z])),
                            vertex_known_error=float(np.mean([abs(v['known'][0]-v['pre'][0]) for v in z])),
                            native_pre_known_sign=sum(np.sign(v['known'][0])==np.sign(v['pre'][0]) for v in z),
                            net_tau_chip=(z[-1]['tau']-z[0]['tau'])/4.)
                # Persist each observation immediately; convert NumPy scalar types.
                row=json.loads(json.dumps(row,default=lambda x:x.item()))
                data.append(row)
                with (out/'observations.jsonl').open('a') as f:
                    f.write(json.dumps(row)+'\n')
    print(json.dumps(data,indent=2))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--prepared',type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    build(a.root.resolve(),o,a.prepared);run(o)
if __name__=='__main__':main()
