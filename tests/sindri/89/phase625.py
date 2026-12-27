#!/usr/bin/env python3
"""625: frozen leave-neighborhood-out local phase residual shadow of selected
75L coherent retry. No selected profile or native verdict changes."""
import argparse,json,os,shutil,subprocess
from pathlib import Path
from audit617 import audit
from trellis623 import KEYS, ORIGINAL, OVERLAY, pairs
from rake624 import replace

OLD=((11499,10083),(11524,10070))
FRESH=((6250101,-27),(6250102,-34))
PHASE=r'''
        // Disjoint local supports ±9..24 sets, after native linear block rotation.
        // Excludes current set and eight neighbors on both sides (FFT excision
        // windows span 6.4 sets). Global native block model still uses all pilots.
        std::vector<std::complex<float>> base_rot(S);
        std::vector<std::complex<double>> residual(S);
        for(int j=0;j<S;j++){
            base_rot[j]=std::polar(1.f,static_cast<float>(-std::arg(*bin)-j*step));
            for(auto c:words[first+j])residual[j]+=std::complex<double>(c*base_rot[j]);
        }
        shadow625.resize(soft.size());
        active625.resize(soft.size()/2);
        angle625.resize(soft.size()/2);
'''
ALT=r'''
            const auto half625=[&](int sign){
                std::complex<double> s(0.,0.);
                double den=0.;int count=0;
                for(int d=9;d<=24;d++){
                    int k=j+sign*d;
                    if(k<0||k>=S)continue;
                    s+=residual[k];den+=std::abs(residual[k]);++count;
                }
                if(count<8||!(den>0)||std::abs(s)<0.55*den)return std::complex<double>(0.,0.);
                return s/std::abs(s);
            };
            const auto l625=half625(-1),r625=half625(1);
            auto corr=std::complex<float>(1.,0.);
            double theta=0.;bool active=false;
            if(std::abs(l625)>0 && std::abs(r625)>0 &&
               std::abs(std::arg(l625*std::conj(r625)))<=M_PI/6){
                theta=std::arg(l625+r625);
                if(std::abs(theta)<=M_PI/4){
                    active=true;
                    corr=std::polar(1.f,static_cast<float>(-theta));
                }
            }
            const auto rr=active?rot*corr:rot;
            WalshRake::SetOut q625=o;
            for(int v=0;v<4;v++)q625.m[v]=(words[first+j][v]*rr).real();
            soft_bits(q625,t.soft_scale,shadow625[b],shadow625[b+1],true);
            active625[first+j]=active;
            angle625[first+j]=active?theta:0.;
'''
FIN=r'''
    r.full625=code; r.info625=info;
    r.shadow625=code;
    r.active625=0;r.angle625=0.;
    r.coherent625=!words.empty();
    if(!words.empty()){
        r.shadow625.clear();
        for(size_t from=0;from<code.size();from+=2*S){
            const auto d=il.deinterleave(std::vector<soft_bit_t>(shadow625.begin()+from,shadow625.begin()+from+2*S));
            r.shadow625.insert(r.shadow625.end(),d.begin(),d.end());
        }
        for(size_t j=0;j<code.size()/2;j++){
            r.active625+=active625[j];r.angle625+=std::abs(angle625[j]);
        }
    }
'''
DUMP=r'''
        // Actual native receiver remains unchanged. Replay full selected code and
        // require identical actual info, then assess frozen shadow with same gate.
        const auto& x625=m75::last_rx();
        const bool valid625=x625.eom_bit==3600&&x625.code.size()==7552&&x625.full625.size()==x625.shadow625.size();
        if(valid625){
            auto assess625=[&](const std::vector<soft_bit_t>& code){
                ViterbiDecoder vv;std::vector<uint8_t> info;
                vv.decode_block(code,info,true);
                m75::RxOut q=x625;
                q.eom_bit=m75::find_eom(info);
                if(q.eom_bit<0)q.eom_bit=m75::find_eom_tolerant(info);
                if(q.eom_bit<0){q.data.clear();return std::make_pair(q,info);}
                const size_t n=std::min(code.size(),2*std::min(info.size(),size_t(q.eom_bit)+32+m75::FLUSH_BITS));
                q.re=m75::reencode(std::vector<uint8_t>(info.begin(),info.begin()+n/2));
                q.code.assign(code.begin(),code.begin()+n);
                q.data=m75::bits_to_bytes(info,size_t(q.eom_bit));
                std::vector<double> d(n);
                for(size_t j=0;j<n;j++)d[j]=code[j]==0?.5:((code[j]<0)!=q.re[j]);
                q.p=std::accumulate(d.begin(),d.end(),0.)/n;
                q.p_block=0;
                q.p_blocks.clear();q.block_fec_mismatches.clear();
                const size_t B=720;
                for(size_t j=0;j<n;j+=B){
                    size_t e=std::min(j+B,n);
                    if(e-j<B/4)continue;
                    q.p_blocks.push_back(std::accumulate(d.begin()+j,d.begin()+e,0.)/(e-j));
                    q.p_block=std::max(q.p_block,q.p_blocks.back());
                }
                q.unreliable=0.;
                for(double a:m75::bit_reliability(q.code,true))q.unreliable+=std::exp(-a/m75::default_tuning().reliability_scale);
                return std::make_pair(q,info);
            };
            const auto base=assess625(x625.full625);
            const auto cand=assess625(x625.shadow625);
            const auto vbase=m75::verdict(base.first,ModeId::M75NL,api::DecodeResult{},true,m75::default_tuning());
            const auto vcan=m75::verdict(cand.first,ModeId::M75NL,api::DecodeResult{},true,m75::default_tuning());
            const bool same=base.second==x625.info625&&base.first.code==x625.code&&base.first.re==x625.re&&
                base.first.p==x625.p&&base.first.p_block==x625.p_block&&base.first.unreliable==x625.unreliable&&
                base.first.data==x625.data&&base.first.eom_bit==x625.eom_bit&&vbase.success==r.success&&vbase.data==r.data;
            if(!same){fprintf(stderr,"L625 base identity failed info=%d code=%d re=%d p=%.17g/%.17g pb=%.17g/%.17g u=%.17g/%.17g\n",int(base.second==x625.info625),int(base.first.code==x625.code),int(base.first.re==x625.re),base.first.p,x625.p,base.first.p_block,x625.p_block,base.first.unreliable,x625.unreliable);std::abort();}
            long err625=0;
            for(size_t j=0;j<data.size();j++){
                uint8_t z=j<vcan.data.size()?vcan.data[j]:uint8_t(~data[j]);
                err625+=__builtin_popcount(unsigned(z^data[j]));
            }
            long softdiff=0;for(size_t j=0;j<x625.full625.size();j++)softdiff+=x625.full625[j]!=x625.shadow625[j];
            fprintf(stderr,"L625 valid=1 coherent=%d active=%ld angle=%.17g softdiff=%ld native_identity=%d shadow_success=%d shadow_eom=%ld shadow_bytes=%zu shadow_err=%ld shadow_exact=%d p=%.17g pb=%.17g u=%.17g\n",
              int(x625.coherent625),x625.active625,x625.angle625,softdiff,int(same),int(vcan.success),cand.first.eom_bit,
              vcan.data.size(),err625,int(vcan.success&&vcan.eom_sequence&&vcan.data==data),cand.first.p,cand.first.p_block,cand.first.unreliable);
        }else fprintf(stderr,"L625 valid=0 native_eom=%ld native_bits=%zu\n",x625.eom_bit,x625.code.size());
'''
def build(s,o):
    src=o/"source";shutil.copytree(s,src)
    p=src/"src/m110a/m75_rx.h";x=p.read_text()
    x=replace(x,"struct RxOut {","struct RxOut {\n    std::vector<soft_bit_t> full625,shadow625;\n    std::vector<uint8_t> info625;\n    long active625=0; double angle625=0.; bool coherent625=false;")
    x=replace(x,"    std::vector<WalshRake::Words> words;","    std::vector<WalshRake::Words> words;\n    std::vector<soft_bit_t> shadow625;\n    std::vector<uint8_t> active625;\n    std::vector<double> angle625;")
    x=replace(x,"        const double step = 2 * M_PI * (bin - pilot.begin()) / n;","        const double step = 2 * M_PI * (bin - pilot.begin()) / n;"+PHASE)
    x=replace(x,"            soft_bits(o, t.soft_scale, soft[b], soft[b + 1], true);","            soft_bits(o, t.soft_scale, soft[b], soft[b + 1], true);"+ALT)
    x=replace(x,"    return rake.shift();\n}",FIN+"\n    return rake.shift();\n}")
    p.write_text(x)
    p=src/"test/m75/ber.cpp";x=p.read_text()
    x=replace(x,ORIGINAL,OVERLAY)
    x=replace(x,"        tot_bits += bits;",DUMP+"\n        tot_bits += bits;")
    p.write_text(x)
    flags=["g++","-std=c++17","-O2","-fno-fast-math","-ffp-contract=off","-D_USE_MATH_DEFINES","-pthread","-I"+str(src/"src"),"-I"+str(src)]
    subprocess.run(flags+[str(src/"api/modem_tx.cpp"),str(src/"api/modem_rx.cpp"),str(src/"test/m75/ber.cpp"),"-o",str(o/"ber")],check=True)
def row(o,seed,kind,sir):
    env={k:v for k,v in os.environ.items() if not k.startswith(("SINDRI_","M75_","M110_"))}
    c=[str(o/"ber"),"--mode","75L","--bytes","450","--snr","10","--seeds",f"{seed}:{seed}","-v"]
    if sir is not None:c+=["--voice",str(sir)]
    r=subprocess.run(c,env=env,check=True,text=True,capture_output=True,timeout=180)
    (o/f"{seed}-{kind}.log").write_text(r.stdout+r.stderr)
    return dict(seed=seed,kind=kind,sir=sir,native=pairs(next(l for l in r.stdout.splitlines() if l.startswith("seed="))),
                shadow=pairs(next(l for l in r.stderr.splitlines() if l.startswith("L625 "))),
                base=pairs(next(l for l in r.stderr.splitlines() if l.startswith("L623BASE")))["hash"],
                mixture=pairs(next(l for l in r.stderr.splitlines() if l.startswith("L623MIX")))["hash"])
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--source",type=Path,required=True);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    by={r["seed"]:r for r in audit(a.root)["voice_sir_m25"]}
    build(a.source.resolve(),o)
    with (o/"records.jsonl").open("x") as f:
        def save(r):f.write(json.dumps(r)+"\n");f.flush();print(r["seed"],r["kind"],r["native"]["err"],r["shadow"],flush=True)
        for t,c in OLD:
            for seed,kind in ((t,"old_wrong"),(c,"old_exact")):
                r=row(o,seed,kind,-25);save(r)
                assert all(r["native"][k]==str(by[seed][k]) for k in KEYS) and r["shadow"]["valid"]=="1"
        for seed,sir in FRESH:
            a=row(o,seed,"clean",None);save(a)
            b=row(o,seed,"speech",sir);save(b)
            assert a["base"]==b["base"] and a["mixture"]!=b["mixture"]
if __name__=="__main__":main()
