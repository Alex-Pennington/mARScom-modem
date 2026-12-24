# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild first and refined lists under new noise on the original lock.
Derive all receiver state from the original trace. The shadow samples
cannot affect tracking or either finger mask."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from native516 import folder, sub, fixture, read
from pairs521 import targets, capture, generated, maxlog, projection, digits
from redraw522 import observations
from noise518 import lock, sample

root=Path('lock523')
t,i=targets[0]
seeds=[5203004,*range(5220001,5220007)]


def build():
    shutil.copytree('native516',root,ignore=shutil.ignore_patterns(
        'private','profile*','probe','*.o'))
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'clean_bb=to_baseband(appe::clean_audio,kSampleRate,4);',r'''
    auto alternate=appe::clean_audio;
    std::vector<double> added(audio.size());
    appe::Rng shadow(std::stoull(std::getenv("DRAW523")),1);
    for(auto& v:added)v=std::sqrt(stats.noise_var)*shadow.normal();
    appe::run_biquads(appe::audio_filter(cfg,kSampleRate),added);
    for(size_t k=0;k<added.size();k++)alternate[k]+=added[k];
    clean_bb=to_baseband(alternate,kSampleRate,4);
'''))
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    at='        std::vector<std::array<cplx, NF * 4>> corr(nsym);'
    s=sub(s,at,at+r'''
        auto alternate=corr;
        std::vector<std::array<bool,NF>> after(nsym);
        std::vector<std::array<double,4>> tracking(nsym);
''')
    at='            for (size_t k = 0; k < A.size(); ++k) corr[i][k] = A[k] * compensate;'
    s=sub(s,at,at+r'''
            tracking[i]={wr,tau,compensate.real(),compensate.imag()};
            if(use_clean)std::abort();
            use_clean=true;
            walsh_corr_rake(in,pos+(long)i*kWalshLen,off,alt,alternate[i].data(),wr,tau);
            use_clean=false;
            for(auto& x:alternate[i])x*=compensate;
''')
    at='            double mw[4];'
    s=sub(s,at,at+r'''
            for(int o=0;o<NF;o++)after[i][o]=(o==R || pw[o]>fing_min);
''')
    start=s.index('        std::vector<double> coded(nbits);',s.index('after[i][o]'))
    end=s.index('        if(ip->input_bits==40 && std::getenv("OUT516"))',start)
    passes=s[start:end].replace('        first1=s1; first2=s2;','')
    assert 'first1' not in passes
    at='            for(auto& a:used)emit(a);'
    s=sub(s,at,at+r'''
            if(idx==5){
                for(auto& a:after)emit(a);
                for(auto& a:tracking)emit(a);
                auto corr=alternate;
                std::vector<double> blk(nbits);
                for(int i=0;i<nsym;i++){
                    double m[4]{};
                    for(int o=0;o<NF;o++)if(after[i][o])
                        for(int d=0;d<4;d++)m[d]+=std::norm(corr[i][4*o+d]);
                    blk[2*i]=(std::max(m[0],m[1])-std::max(m[2],m[3]))/kWalshLen;
                    blk[2*i+1]=(std::max(m[0],m[2])-std::max(m[1],m[3]))/kWalshLen;
                }
'''+passes+r'''
                emit(v);emit(refined);emit(blk);emit(rescored);
                for(auto& a:corr)emit(a);
            }
''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ilock523',
                    '-DM110D_WALSH_FING_THR=2.0','lock523/bench.cpp',
                    '-o','lock523/probe'],check=True)


def shadow(seed,z,adj,obs):
    env={k:v for k,v in os.environ.items() if not k.endswith(
        ('479','510','511','512','513','514','515','516'))}
    env.update(FADE479=str(t[1]),NOISE479=str(t[2]),OUT516='1',BASE516='1',DRAW523=str(seed))
    with TemporaryDirectory(dir=root) as d:
        dest=Path(d)
        run=subprocess.run([(root/'probe').resolve(),str(t[0]),'short',
            str(t[3]),'-75','-20','.5','-6','300','2700','single','0'],
            cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=180)
        truth,out=run.stdout.splitlines()
        assert truth==fixture(t[0]) and out.split()[1:5]==['1','1','1','360']
        original=sorted(folder(t).glob('block-*'))
        assert original and [x.name for x in original]==sorted(x.name for x in dest.glob('block-*'))
        for path in original:
            actual=(dest/path.name).read_bytes()
            old=path.read_bytes()
            assert actual.startswith(old) if path.name=='block-5' else actual==old
        raw=(dest/'block-5').read_bytes()[len((folder(t)/'block-5').read_bytes()):]
        with (dest/'base').open('rb') as f:
            freq=np.fromfile(f,'f8',1).item()
            base=np.fromfile(f,'c16').reshape(2,-1)
    pos,hz=lock(t,i,z,adj)
    samples=pos+2*np.arange(z.count)
    assert abs(hz-freq)<1e-7
    for wave,ref in zip(base,[z.y[1],obs]):
        np.testing.assert_allclose(sample(wave,freq,samples),ref,atol=1e-8,rtol=0)
    after=np.frombuffer(raw,'?',600).reshape(40,15)
    track=np.frombuffer(raw,'f8',160,600).reshape(40,4)
    bits=np.frombuffer(raw,'i4',80,1880).reshape(2,40)
    soft=np.frombuffer(raw,'f8',160,2200).reshape(2,80)
    corr=np.frombuffer(raw,'c16',offset=3480).reshape(40,15,4)
    original=read(t,i)
    native=(bits,soft,corr,original[3])
    np.testing.assert_allclose(maxlog((abs(corr)**2*after[:,:,None]).sum(1)/32).ravel(),
                               soft[0],atol=1e-10,rtol=0)
    projection(native)
    if seed==t[2]:
        np.testing.assert_array_equal(bits,original[0])
        for a,b in zip(native[1:3],original[1:3]):
            np.testing.assert_allclose(a,b,atol=1e-9,rtol=0)
    return soft,after,track


def bank():
    if not (root/'probe').exists():
        build()
    z,adj=capture(t,i)
    obs=np.vstack([z.y[1],observations(t,z,adj,i,seeds[1])])
    cache=root/'soft.npz'
    if not cache.exists():
        records=[shadow(n,z,adj,v) for n,v in zip(seeds,obs)]
        for _,after,track in records:
            np.testing.assert_array_equal(after,records[0][1])
            np.testing.assert_array_equal(track,records[0][2])
        np.savez(cache,soft=np.stack([r[0] for r in records]),after=after,track=track)
    with np.load(cache) as data:
        soft=data['soft']
        print('mask differences',int((data['after']!=read(t,i)[3]).sum()),flush=True)
    return z,adj,obs,soft


def natural(soft):
    return [generated(x.reshape(40,2))[1] for x in soft]


if __name__=='__main__':
    z,adj,obs,soft=bank()
    for n,ll in zip(seeds,soft):
        paths=natural(ll)
        union=np.unique(np.vstack(paths),axis=0)
        if n==seeds[0]:
            np.testing.assert_array_equal(union,np.unique(z.d[:-1],axis=0))
        print(n,len(union),[int((d==z.d[-1]).all(1).sum()) for d in paths],flush=True)
