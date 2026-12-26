# SPDX-License-Identifier: GPL-3.0-or-later
"""603: trace native recovery overwrite, plus diagnostic chronological held fits.

The native winner and original are never changed. No reference data in RX.
Use only new public synthetic 602 cases and disjoint controls, not archive.
"""
import argparse, json, os, shutil, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
import numpy as np
import marginal602 as p
import timing599 as t

# Bounded replay of the newly observed 6020104 only, plus disjoint seeds.
PANEL=((6020104,-12,('base','drift+','drift-')),
       (6030101,-6,('base','drift+','drift-','phase+','null')),
       (6030102,-12,('base','drift+','drift-','phase-','null')))

def build(root,out,prepared):
    if prepared:
        shutil.copytree(prepared/'source',out/'source')
    else:
        t.build(root,out,None)
    src=out/'source'; f=src/'m110d/appd_walsh.h';s=f.read_text()
    s=t.b.once(s,'auto score = [&](uint64_t word) {','auto score = [&](uint64_t word, bool trace603=false) {')
    s=t.b.once(s,'        double best = 0;\n        for (int j = 0; j < alignments; ++j)',
r'''
        if (trace603) {
            // Reuse the native candidate waveform and timing grid. Train only
            // FIRST half of each 20 ms interval; score second half without
            // refitting. Candidate identities were already chosen by native
            // full-data search: not independent acceptance evidence.
            for (int j=0;j<alignments;++j) {
                double trerr=0,trer=0,he=0,hr=0;int valid=0;
                for (int start=0;start<count;start+=step) {
                    double aa=0,bb=0; cplx ab{},ay{},by{};
                    int mid=start+step/2;
                    for (int k=start;k<mid;++k) {
                        aa+=std::norm(a[k]);bb+=std::norm(b[k]);ab+=std::conj(a[k])*b[k];
                        ay+=std::conj(a[k])*received[j][k];
                        by+=std::conj(b[k])*received[j][k];
                    }
                    double det=aa*bb-std::norm(ab);
                    if (!(det>0)) continue;
                    cplx ga=(bb*ay-ab*by)/det,gb=(aa*by-std::conj(ab)*ay)/det;
                    for(int k=start;k<start+step;++k) {
                        cplx y=received[j][k], e=y-a[k]*ga-b[k]*gb;
                        if(k<mid){trerr+=std::norm(e);trer+=std::norm(y);}
                        else {he+=std::norm(e);hr+=std::norm(y);}
                    }
                    ++valid;
                }
                std::fprintf(stderr,"Z603 %ld %010llx %d %.17g %.17g %.17g %d %d\n",
                    block,(unsigned long long)word,j-timing_radius,
                    energy[j]>0?explained[j]/energy[j]:-100.,
                    trer>0?1-trerr/trer:-100.,hr>0?1-he/hr:-100.,
                    valid,count/step);
            }
        }
        double best = 0;
        for (int j = 0; j < alignments; ++j)''')
    s=t.b.once(s,'    std::vector<int> result(channels);\n    for (int i = 0; i < channels; ++i)',
r'''
    if(std::getenv("SINDRI_REC603")) {
        long rank=-1;
        for(size_t i=0;i<ranked.size();++i) if(ranked[i].second==best.second){rank=long(i);break;}
        double base603=score(initial,true),final603=score(best.second,true);
        if(final603!=best.first)std::abort();
        std::fprintf(stderr,"V603 %ld %.17g %d %010llx %010llx %.17g %.17g %ld %zu %d\n",
            block,timing,delay,(unsigned long long)initial,(unsigned long long)best.second,
            base603,final603,rank,ranked.size(),in.sps);
    }
    std::vector<int> result(channels);
    for (int i = 0; i < channels; ++i)''')
    s=t.b.once(s,'''            if (recovery_delay)
                refined = walsh_recover(in, pos - nsym * kWalshLen, recovery_timing, recovery_delay,
                                        s1, s2, code, refined, ip->increment);''',
r'''            if (recovery_delay) {
                if(std::getenv("SINDRI_REC603"))std::fprintf(stderr,"Q603 %ld %ld %.17g %d %.17g %d\n",
                    bi595,pos-nsym*kWalshLen,bq,alt_wins,recovery_timing,recovery_delay);
                refined = walsh_recover(in, pos - nsym * kWalshLen, recovery_timing, recovery_delay,
                                        s1, s2, code, refined, ip->increment);
            }''')
    f.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0',
                    '-I'+str(src),str(src/'probe.cpp'),'-o',str(out/'probe')],check=True)

def run(out):
    path=out/'summary.jsonl'; assert not path.exists()
    for seed,snr,arms in PANEL:
        rng=np.random.default_rng(seed); bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as td:
            d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
            env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
            subprocess.run([out/'probe','tx',d/'bits',d/'clean'],env=env,check=True,capture_output=True,text=True)
            x=np.fromfile(d/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
            base=x+.55*np.r_[np.zeros(10),x[:-10]]
            start=len(x)-1920-6*5120
            for arm in arms:
                y=t.render(base,start,arm)+noise
                f=d/'audio';y.tofile(f)
                env.pop('SINDRI_REC603',None);env.update(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1')
                a=subprocess.run([out/'probe',f],env=env,check=True,capture_output=True,text=True)
                env['SINDRI_REC603']='1'
                q=subprocess.run([out/'probe',f],env=env,check=True,capture_output=True,text=True)
                assert q.stdout==a.stdout
                # Outside only added lines, all inherited traces must be identical.
                assert a.stderr.splitlines()==[l for l in q.stderr.splitlines() if not l.startswith(('Q603 ','V603 ','Z603 '))]
                st,sy,words,hs=t.prev.parse(q.stderr);got=t.b.parse_result(q.stdout)
                calls=[];detail=defaultdict(list);sig={}
                for l in q.stderr.splitlines():
                    z=l.split()
                    if not z:continue
                    if z[0]=='Q603':
                        bi,pos=map(int,z[1:3]);sig[pos]=(bi,float(z[3]),int(z[4]),float(z[5]),int(z[6]))
                    elif z[0]=='Z603':
                        pos=int(z[1]);word=z[2]
                        detail[pos,word].append(dict(alignment=int(z[3]),full=float(z[4]),train=float(z[5]),
                            held=float(z[6]),valid=int(z[7]),windows=int(z[8])))
                    elif z[0]=='V603':
                        pos=int(z[1]); bi,bq,alt,tau,delay=sig[pos];assert tau==float(z[2]) and delay==int(z[3])
                        orig,win=z[4:6];scores=[]
                        for word in (orig,win):
                            zz=detail[pos,word];n=min(len(zz),3);zz=zz[:n]
                            assert len(zz)==3 and all(w['valid']==w['windows'] for w in zz)
                            j=max(range(len(zz)),key=lambda i:zz[i]['train'])
                            # Only aggregate metrics; do not persist word values.
                            scores.append(dict(full=max(w['full'] for w in zz),train=zz[j]['train'],
                             held=zz[j]['held'],alignment=zz[j]['alignment'],grid=zz))
                        assert abs(scores[0]['full']-float(z[6]))<1e-11 and abs(scores[1]['full']-float(z[7]))<1e-11
                        errors=t.prev.errors(words,bits,bi) if bi<6 else None
                        calls.append(dict(block=bi,bq=bq,alt=alt,timing=tau,delay=delay,
                            changed=orig!=win,rank=int(z[8]),ranked=int(z[9]),sps=int(z[10]),
                            errors=errors,scores=scores))
                row=dict(seed=seed,snr=snr,arm=arm,trace_identity=True,eom=bool(got[2]),bits=got[3],
                    exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                    errors=[t.prev.errors(words,bits,j) for j in range(6)],calls=calls)
                row=json.loads(json.dumps(row,default=lambda x:x.item()))
                with path.open('a') as fh:fh.write(json.dumps(row)+'\n')
                print(seed,arm,row['exact'],row['eom'],[(c['block'],c['changed'],c['errors']) for c in calls],flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prepared',type=Path);a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    build(a.root.resolve(),out,a.prepared.resolve() if a.prepared else None);run(out)
if __name__=='__main__':main()
