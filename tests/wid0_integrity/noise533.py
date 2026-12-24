# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic attribution only. Replay the exact locked timing at 5330301
and compare one fixed rival against truth. No transmitted bits in decisions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os
from shutil import copytree
from prepare530 import compile_probe
from trace529 import change, run, unpack
from template533 import shape, read, evaluate, BANDS, word, map529, lag531, project, np, json, ROOT
from audit525 import matrix
from verify529 import metrics
from smooth532 import smooth

dest=Path('noise533')
seed=5330301


def build():
    dest.mkdir(mode=0o700)
    for name in ('channel','m110d'):
        copytree(lag531.dest/name,dest/name)
    h=dest/'channel/appe_channel.h'
    key='        double sd = std::sqrt(v);'
    h.write_text(change(h.read_text(),key,'        clean533=y;\n'+key))
    h=dest/'m110d/appd_rx.h'
    line=next(x for x in h.read_text().splitlines() if 'cplx v = f > 0' in x)
    h.write_text(change(h.read_text(),line,
        '        const auto& samples533=which533<0 ? y_ : waves533.at(which533);\n'+
        line.replace('y_','samples533')))
    src=r'''
#include <complex>
#include <vector>
inline std::vector<double> clean533;
inline std::vector<std::vector<std::complex<double>>> waves533;
inline int which533=-1;
'''+(lag531.dest/'bench.cpp').read_text()
    key='    if(mode=="null"){'
    src=change(src,key,r'''
    auto save533=[&](std::vector<double> v){
        if(v.size()!=audio.size())std::abort();
        appe::run_biquads(appe::audio_filter(cfg,kSampleRate),v);
        waves533.push_back(to_baseband(v,kSampleRate,kSampleRate/(int)kSymbolRate));
    };
    save533(clean533);
    for(int j=0;j<5;j++){
        appe::Rng gen(j ? 5332000+j : std::stoull(std::getenv("NOISE526")),1);
        std::vector<double> v(audio.size());
        for(auto& x:v)x=std::sqrt(stats.noise_var)*gen.normal();
        save533(v);
    }
''' +key)
    (dest/'bench.cpp').write_text(src)
    h=dest/'m110d/appd_walsh.h'
    key='    for(auto& y:received)vector(y);'
    h.write_text(change(h.read_text(),key,key+r'''
    if(index==3){
        auto f=std::fopen(std::getenv("WAVES533"),"wbx");
        if(!f)std::abort();
        for(which533=0;which533<int(waves533.size());which533++)
            for(int j=0;j<alignments;++j)for(int k=0;k<count;k++){
                auto v=in.sample(block+(first+stride*k)/(in.sps*in.clock_ratio),
                                 timing+j-timing_radius);
                if(std::fwrite(&v,sizeof(v),1,f)!=1)std::abort();
            }
        which533=-1;
        if(std::fclose(f))std::abort();
    }
'''))
    compile_probe(dest)


def samples():
    p=ROOT/str(seed)
    t,order,noise,sha,[stock]=json.loads((p/'receiver').read_text())
    if not (dest/'ready').exists():
        with TemporaryDirectory(dir=dest) as path:
            q=Path(path)
            with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                            TRACE529=str(q/'trace'),LAG531='10',WAVES533=str(q/'samples')):
                digest,(_,_,[out]),_=run(t,order,q/'audio',False,dest/'probe')
            assert digest==sha and out==stock
            assert (q/'trace.3').read_bytes()==(lag531.dest/str(seed)/'lag10.3').read_bytes()
            (q/'samples').rename(dest/'samples')
            (dest/'ready').write_text(sha)
    assert (dest/'ready').read_text()==sha
    with patch.object(map529,'root',lag531.dest):
        z=map529.grid(seed,'lag10',3)
    obs=np.fromfile(dest/'samples',complex).reshape(6,*z.y.shape)
    residual=abs(z.y-obs[0]-obs[1]).max()
    assert residual<1e-10
    print('reconstruction residual',residual)
    rec=read(seed)
    fit=evaluate(rec)['blind']
    assert fit['accepted']==10 and set(v[1] for v in fit['choices'])=={2}
    return shape(z,BANDS[2],rec.frequency,10),np.concatenate((obs[:1],z.y[None],obs[:1]+obs[2:]))


def contrast(z,w,obs,whole):
    """Train on each row, test against each column. Preserve native guard."""
    k=np.arange(z.y.shape[1])+z.start
    x=matrix(z,w)
    if whole:
        v=np.polynomial.legendre.legvander((k+.5)/1280-1,2)
        x=(x[:,:,None]*v[:,None,:]).reshape(len(k),6)
    loss=np.zeros((len(obs),len(obs),3))
    seen=np.zeros(len(k),int)
    for i in range(40):
        lo=64*i
        hi=lo+64
        test=(k>=lo)&(k<hi)
        train=(k<lo-z.guard)|(k>=hi+z.guard)
        if not whole:
            train&=(k>=lo-128)&(k<hi+128)
        co,_,rank,_=np.linalg.lstsq(x[train],obs[:,:,train].reshape(-1,train.sum()).T,rcond=None)
        assert rank==x.shape[1]
        pred=(x[test]@co).T.reshape(len(obs),3,-1)
        loss+=(abs(pred[:,None]-obs[:,:,test][None])**2).sum(-1)
        seen+=test
    assert (seen==1).all()
    loss/=(abs(obs)**2).sum(-1)[None,:,:]
    np.testing.assert_allclose(1-loss[1,1],smooth(z,w) if whole else metrics(z,w)[3:]+1,
                               rtol=0,atol=1e-11)
    return loss


def diagnose():
    z,obs=samples()
    rivals=[project(z,j)[2] for j in (1,2)]
    truth=word(unpack((ROOT/str(seed)/'reference').read_text())[120:160])
    for whole in [False,True]:
        ref=contrast(z,truth,obs,whole)
        for rival in rivals:
            print('quadratic' if whole else 'local','rival errors',int(rival^truth).bit_count())
            diff=1000*(contrast(z,rival,obs,whole)-ref)
            for label,cross in [("control fit original test",diff[2:,1]),("original fit control test",diff[1,2:])]:
                print(label,"positive",(cross>0).sum(0),"min",cross.min().round(3),"max",cross.max().round(3))
            for a,b in [(0,0),(0,1),(1,0),(1,1)]+[(j,j) for j in range(2,len(obs))]:
                print(a,b,np.round(diff[a,b],3))


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    diagnose()
