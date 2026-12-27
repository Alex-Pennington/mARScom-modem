#!/usr/bin/env python3
"""624: selected native RAKE/soft provenance, same-input excision diagnostic.
Trace capture in an isolated public-source copy; no decoder or gate change."""
import argparse, hashlib, json, os, shutil, struct, subprocess
from pathlib import Path
import numpy as np
from audit617 import audit
from trellis623 import KEYS, ORIGINAL, OVERLAY, pairs

OLD=((11499,10083),(11524,10070))
FRESH=((6240101,-25),(6240102,-33))
PIN="c742cd545d02e58e4d5e42a8aeceaa887a60440d"
# fixed 18 doubles before the 7 tap vectors:
# base, step, noise, wsum, raw metrics[4], final metrics[4], final noise,
# coherent flag, scale, weight floor, per-tap noise flag, kappa.
TRACE_STRUCT=r'''
struct Trace624Row {
    std::array<double,18> h{};
    std::vector<double> taps;
};
struct Trace624 {
    std::vector<Trace624Row> rows;
};
'''
DEM=r'''
        if (trace624) {
            Trace624Row obs;
            obs.h = {double(b),double(step_),noise_,wsum,
              o.m[0],o.m[1],o.m[2],o.m[3],o.m[0],o.m[1],o.m[2],o.m[3],
              o.noise_m,0.,t_.soft_scale,t_.weight_floor,double(t_.per_tap_noise),o.kappa};
            obs.taps.reserve(7*ntaps_);
            for (const auto* z:{&wgt,&prof_,&lose_,&e})
                obs.taps.insert(obs.taps.end(),z->begin(),z->end());
            trace624->rows.push_back(std::move(obs));
        }
'''
COH=r'''
            if (rake.trace624) {
                auto& h = rake.trace624->rows.at(first+j).h;
                for(int v=0;v<4;v++) h[8+v]=o.m[v];
                h[12]=o.noise_m; h[13]=1.;
            }
'''
FINISH=r'''
    if (rake.trace624) {
        r.trace624=rake.trace624; r.physical624=soft;
        const auto ip=il.params();
        r.il624={ip.rows,ip.cols,ip.row_inc,ip.col_inc};
        // Identity labels in float exactly represent all 720 integer indices.
        std::vector<float> labels(2*S);
        for(int j=0;j<2*S;j++) labels[j]=float(j);
        r.perm624=il.interleave_float(labels);
    }
'''
EX=r'''
        if (std::getenv("SINDRI_TRACE624")) {
            double before=0,after=0;
            for(long k=0;k<nb;k++){
                before+=pw[f*nb+k]; after+=std::norm(buf[k_lo+k]);
            }
            fprintf(stderr,"L624EX frame=%ld start=%ld n=%zu h=%zu hit=%d weighted=%d floor=%.17g before=%.17g after=%.17g\n",
              f,(f-3)*long(H),N,H,int(hit[f]),int(w),fl[f],before,after);
        }
'''
DUMP=r'''
            if (const char* p624=std::getenv("SINDRI_TRACE624")) {
                std::ofstream z(p624,std::ios::binary);
                const auto* v=x.trace624.get();
                const size_t nr=v?v->rows.size():0;
                const size_t taps=nr?v->rows[0].taps.size()/7:0;
                const double h624[]={double(nr),double(taps),double(x.physical624.size()),double(x.perm624.size()),
                  double(x.il624[0]),double(x.il624[1]),double(x.il624[2]),double(x.il624[3]),
                  x.p,x.p_block,x.unreliable,x.snr_db,double(x.eom_bit),
                  double(x.acq.data_start),double(x.acq.freq_offset_hz),double(x.signal_sets),
                  double(x.blocks),double(x.cm624),double(x.alt624),double(x.excised_frames)};
                z.write(reinterpret_cast<const char*>(h624),sizeof h624);
                for(float v:x.perm624){double d=v;z.write(reinterpret_cast<const char*>(&d),8);}
                z.write(reinterpret_cast<const char*>(x.physical624.data()),x.physical624.size());
                if(v)for(const auto& a:v->rows){
                    if(a.taps.size()!=taps*7)std::abort();
                    z.write(reinterpret_cast<const char*>(a.h.data()),18*8);
                    z.write(reinterpret_cast<const char*>(a.taps.data()),a.taps.size()*8);
                }
                if(!z)std::abort();
            }
'''
def replace(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b)
def overlay(s):
    p=s/'src/m110a/m75_rx.h';x=p.read_text()
    x=replace(x,'class WalshRake {',TRACE_STRUCT+'\nclass WalshRake {')
    x=replace(x,'        ntaps_ = 2 * half_ + 1;', '        ntaps_ = 2 * half_ + 1;\n        if(std::getenv("SINDRI_TRACE624")) trace624=std::make_shared<Trace624>();')
    x=replace(x,'    using Words = std::array<std::complex<float>, 4>;', '    std::shared_ptr<Trace624> trace624;\n    using Words = std::array<std::complex<float>, 4>;')
    x=replace(x,'        // follow the channel: winner\'s tap energies into the profile, losers\' into the floor',DEM+'\n        // follow the channel: winner\'s tap energies into the profile, losers\' into the floor')
    x=replace(x,'struct RxOut {','struct RxOut {\n    std::shared_ptr<Trace624> trace624;\n    std::vector<soft_bit_t> physical624;\n    std::vector<float> perm624;\n    std::array<int,4> il624{};\n    bool cm624=false, alt624=false;')
    x=replace(x,'            soft_bits(o, t.soft_scale, soft[b], soft[b + 1], true);','            soft_bits(o, t.soft_scale, soft[b], soft[b + 1], true);'+COH)
    x=replace(x,'    return rake.shift();\n}',FINISH+'\n    return rake.shift();\n}')
    x=replace(x,'    if (!r.preamble) {\n        char buf[120];','    r.cm624=cm; r.alt624=alt;\n    if (!r.preamble) {\n        char buf[120];')
    p.write_text(x)
    p=s/'src/m110a/m75_excise.h';x=p.read_text()
    x=replace(x,'#include <algorithm>','#include <algorithm>\n#include <cstdio>\n#include <cstdlib>')
    x=replace(x,'        detail::fft_inplace(buf, true);\n        const long s0 = (f - 3)',EX+'\n        detail::fft_inplace(buf, true);\n        const long s0 = (f - 3)')
    p.write_text(x)
    p=s/'test/m75/ber.cpp';x=p.read_text()
    x=replace(x,ORIGINAL,OVERLAY)
    x=replace(x,'            const m75::RxOut& x = m75::last_rx();','            const m75::RxOut& x = m75::last_rx();'+DUMP)
    p.write_text(x)
def build(s,o):
    src=o/'source';shutil.copytree(s,src);overlay(src)
    flags=["g++","-std=c++17","-O2","-fno-fast-math","-ffp-contract=off","-D_USE_MATH_DEFINES","-pthread","-I"+str(src/"src"),"-I"+str(src)]
    subprocess.run(flags+[str(src/"api/modem_tx.cpp"),str(src/"api/modem_rx.cpp"),str(src/"test/m75/ber.cpp"),"-o",str(o/"ber")],check=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def perm(rows,cols,ri,ci):
    n=rows*cols;mat=np.full((rows,cols),-1);r=c=0
    for i in range(n):
        assert mat[r,c]==-1;mat[r,c]=i;r=(r+ri)%rows
        if r==0:c=(c+1)%cols
    a=[];r=c=last=0
    for i in range(n):
        a.append(mat[r,c]);r=(r+1)%rows;c=(c+ci)%cols
        if r==0:c=(last+1)%cols;last=c
    assert sorted(a)==list(range(n))
    return np.array(a)
def margins(m,noise,scale,coh):
    v=np.where(coh[:,None],m,np.sqrt(np.maximum(0,m)))
    # native Table IX inverse groups bit0 [0,1] vs [2,3]; bit1 [0,3] vs [1,2]
    out=np.stack([np.maximum(v[:,0],v[:,1])-np.maximum(v[:,2],v[:,3]),
                  np.maximum(v[:,0],v[:,3])-np.maximum(v[:,1],v[:,2])],axis=1)
    # native scale multiplication then division
    return (scale[:,None]*out)/np.sqrt(np.maximum(1e-30,noise[:,None]))
def quant(x):return np.clip(np.sign(x)*np.floor(np.abs(x)+.5),-127,127).astype(np.int8)
def run(o,seed,label,sir,excise,trace=True):
    env={k:v for k,v in os.environ.items() if not k.startswith(("SINDRI_","M75_","M110_"))}
    stem=o/f"{seed}-{label}-{'on' if excise else 'off'}-{'trace' if trace else 'plain'}"
    def file(ext):return Path(str(stem)+ext)
    cmd=[str(o/"ber"),"--mode","75L","--bytes","450","--snr","10","--seeds",f"{seed}:{seed}","-v",
         "--trace",str(file(".code")),"--save",f"{seed}:{file('.f32')}"]
    if sir is not None:cmd+=["--voice",str(sir)]
    if not excise:cmd+=["--no-excise"]
    if trace:env["SINDRI_TRACE624"]=str(file(".rake"))
    r=subprocess.run(cmd,env=env,check=True,text=True,capture_output=True,timeout=180)
    file(".log").write_text(r.stdout+r.stderr)
    native=pairs(next(l for l in r.stdout.splitlines() if l.startswith("seed=")))
    code=file(".code").read_bytes();s,ok,n,nt=struct.unpack_from("<iiii",code)
    assert s==seed and ok==int(native["success"]) and len(code)==16+2*n+nt
    audio=sha(file(".f32"));file(".f32").unlink()
    # generated synthetic wanted bits never stored in Git.
    file(".f32.wanted").unlink();file(".f32.other").unlink()
    basic=dict(seed=seed,label=label,sir=sir,excise=excise,native=native,n=n,nt=nt,
               code_sha=hashlib.sha256(code).hexdigest(),audio=audio,
               base=next(pairs(l)["hash"] for l in r.stderr.splitlines() if l.startswith("L623BASE")))
    if not trace:return basic
    raw=file(".rake").read_bytes()
    head=np.frombuffer(raw[:160],dtype="<f8")
    nr,ntap,ns,B,rows,cols,ri,ci=map(int,head[:8]);p,pb,u,snr,eom,start,foff,signal,blocks,cm,alt,excframes=head[8:]
    basic.update(eom=eom,start=start,foff=foff,signal=signal,blocks=blocks,cm=cm,alt=alt,excframes=excframes,sets=nr)
    if nr==0:
        assert not n;return basic
    order=np.frombuffer(raw[160:160+B*8],dtype="<f8").astype(int);idx=160+B*8
    assert np.array_equal(perm(rows,cols,ri,ci),order)
    physical=np.frombuffer(raw[idx:idx+ns],dtype=np.int8);idx+=ns
    obs=np.frombuffer(raw[idx:],dtype="<f8").reshape(nr,18+7*ntap);h=obs[:,:18]
    w,prof,lose,*e=np.split(obs[:,18:],7,axis=1)
    e=np.stack(e,axis=1)
    assert ns==nr*2
    expect_w=np.maximum(0,prof-h[:,15,None]*np.where(h[:,16,None]>0,np.maximum(h[:,2,None],lose),h[:,2,None]))
    expect_w[np.sum(expect_w,axis=1)<=0]=1
    assert np.array_equal(w,expect_w)
    m=np.sum(w[:,None,:]*e,axis=2)
    assert np.allclose(m,h[:,4:8],rtol=2e-13,atol=1e-25)
    assert np.allclose(np.sum(w,axis=1),h[:,3],rtol=2e-13,atol=1e-25)
    z=margins(h[:,8:12],h[:,12],h[:,14],h[:,13]>0)
    # only complete physical blocks are processed coherently, so validate code-scored bits,
    # not unprocessed tail or overwritten non-selected hypotheses
    full=(ns//B)*B
    tocode=lambda x:x.reshape(-1,B)[:,np.argsort(order)].reshape(-1)[:n]
    actual=np.frombuffer(code[16:16+n],dtype=np.int8)
    chosen=np.frombuffer(code[16+n:16+2*n],dtype=np.uint8)
    truth=np.frombuffer(code[16+2*n:],dtype=np.uint8)
    assert n<=full and np.array_equal(tocode(physical[:full]),actual)
    pred=tocode(quant(z).reshape(-1)[:full])
    assert np.array_equal(pred,actual), (seed,label,excise,np.count_nonzero(pred!=actual))
    p0=np.mean(np.where(actual==0,.5,(actual<0)!=chosen))
    assert abs(p0-p)<1e-14
    dis=np.where(actual==0,.5,(actual<0)!=chosen)
    pb0=max((np.mean(dis[j:j+B]) for j in range(0,n,B) if len(dis[j:j+B])>=B//4),default=0.)
    assert abs(pb0-pb)<1e-14
    basic.update(tap_sets=nr,ntap=ntap,soft_identity=n,p=p,pb=pb,u=u,snr=snr,
                 coherent_sets=int(h[:,13].sum()),preamble_base=h[0,0],last_base=h[-1,0],
                 geometry=hashlib.sha256(np.ascontiguousarray(h[:,:2]).tobytes()).hexdigest(),
                 hard_wrong_prefix=int(np.sum((actual[:min(n,nt)]<0)!=truth[:min(n,nt)])))
    # Native physical metrics and independent weighted replay completely captured before
    # score truth; report support only at true scored extent, never a no-EOM miss.
    frame_rows=[pairs(l) for l in r.stderr.splitlines() if l.startswith("L624EX")]
    if frame_rows:
        pre=sum(float(x["before"]) for x in frame_rows);post=sum(float(x["after"]) for x in frame_rows)
        basic.update(ex_frames=len(frame_rows),ex_hits=sum(int(x["hit"]) for x in frame_rows),
          ex_weighted=sum(int(x["weighted"]) for x in frame_rows),ex_band_retained=post/pre)
    if n==nt==7552 and eom==3600:
        zz=tocode(z.reshape(-1)[:full]);conf=(chosen!=truth)
        native_support=zz*(1-2*chosen.astype(int))
        # Fixed diagnostic metric alternatives; no output selection or demand of gains.
        unweighted=e.sum(axis=2);peak=e[np.arange(nr),:,np.argmax(w,axis=1)]
        u_alt=margins(unweighted,h[:,2]*ntap,h[:,14],np.zeros(nr,dtype=bool))
        p_alt=margins(peak,h[:,2],h[:,14],np.zeros(nr,dtype=bool))
        ua=tocode(u_alt.reshape(-1)[:full]);pa=tocode(p_alt.reshape(-1)[:full])
        basic.update(coded_wrong=int(conf.sum()),support_positive=int(np.sum(conf&(native_support>0))),
             support_negative=int(np.sum(conf&(native_support<0))),support_zero=int(np.sum(conf&(native_support==0))),
             support_sum=float(native_support[conf].sum()),support_min=float(native_support[conf].min()) if conf.any() else None,
             support_max=float(native_support[conf].max()) if conf.any() else None,
             wrong_saturated=int(np.sum(conf&(abs(actual)==127))),
             native_truth_strong_wrong=int(np.sum((zz*(1-2*truth.astype(int)))< -127)),
             raw_uniform_truth_strong_wrong=int(np.sum((ua*(1-2*truth.astype(int)))< -127)),
             raw_peak_truth_strong_wrong=int(np.sum((pa*(1-2*truth.astype(int)))< -127)),
             uniform_wrong_code_support=int(np.sum(conf&(ua*(1-2*chosen.astype(int))>0))),
             peak_wrong_code_support=int(np.sum(conf&(pa*(1-2*chosen.astype(int))>0))))
        if frame_rows:
            # A set centre's nearest FFT frame centre; frame 0 begins -3H.
            H=int(frame_rows[0]["h"]);N=int(frame_rows[0]["n"])
            physical_idx=np.arange(full).reshape(-1,B)[:,np.argsort(order)].reshape(-1)[:n]//2
            error_sets=np.unique(physical_idx[conf]);support_sets=np.unique(physical_idx[conf&(native_support>0)])
            v=np.asarray([float(x["after"])/max(1e-300,float(x["before"])) for x in frame_rows])
            # capture-local sample index, 32 symbols by 20 samples;
            # centres of excision frame f are (f-3)*H+N/2.
            near=np.rint((h[:,0]+320+3*H-N/2)/H).astype(int)
            valid=(near>=0)&(near<len(v));near=np.clip(near,0,len(v)-1)
            def med(ii):return float(np.median(v[near[ii[valid[ii]]]])) if len(ii) and valid[ii].any() else None
            basic.update(ex_error_sets=len(error_sets),ex_support_sets=len(support_sets),
                         ex_error_med=med(error_sets),ex_support_med=med(support_sets),
                         ex_all_med=med(np.arange(min(nr,full//2))))
    return basic
def compare(a,b):
    assert a["audio"]==b["audio"] and a["base"]==b["base"]
    keys=("start","foff","n","eom","signal","blocks","preamble_base","last_base","sets","coherent_sets","alt","cm","geometry")
    aligned=a["n"]==b["n"]==a["nt"]==b["nt"]==7552 and a.get("eom")==b.get("eom")==3600 and all(k in a and k in b and a[k]==b[k] for k in keys)
    # Per-set identity requires actual per-set base equality too; only when paths
    # and geometry align; no coordinate imputation on extent-mismatched no-excise.
    return dict(seed=a["seed"],label=a["label"],aligned_extent_geometry=aligned,
                differences={k:[a.get(k),b.get(k)] for k in keys if a.get(k)!=b.get(k)})
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--source",type=Path,required=True);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    by={r["seed"]:r for r in audit(a.root)["voice_sir_m25"]}
    build(a.source.resolve(),o)
    with (o/"records.jsonl").open("x") as f,(o/"pairs.jsonl").open("x") as g:
        def save(r):f.write(json.dumps(r,allow_nan=False)+"\n");f.flush();print(r["seed"],r["label"],r["excise"],r["native"]["err"],r.get("coded_wrong"),r.get("support_positive"),r.get("soft_identity"),flush=True)
        def pair(seed,label,sir,old=False):
            on=run(o,seed,label,sir,True);save(on)
            if old:
                assert all(on["native"][k]==str(by[seed][k]) for k in KEYS)
            off=run(o,seed,label,sir,False);save(off)
            for arm in (on,off):
                plain=run(o,seed,label,sir,arm["excise"],False)
                assert all(plain[k]==arm[k] for k in ("native","n","nt","code_sha","audio","base"))
            on["trace_identity"]=off["trace_identity"]=True
            if old and "no_excise" in by[seed]:
                assert all(off["native"][k]==str(v) for k,v in by[seed]["no_excise"].items())
            comp=compare(on,off);comp["trace_identity_both"]=True;g.write(json.dumps(comp)+"\n");g.flush();return on,off
        for t,c in OLD:
            pair(t,"old_wrong",-25,True);pair(c,"old_exact",-25,True)
        for seed,sir in FRESH:
            a,_=pair(seed,"clean",None);b,_=pair(seed,"speech",sir)
            assert a["base"]==b["base"] and a["audio"]!=b["audio"]
if __name__=="__main__":main()
