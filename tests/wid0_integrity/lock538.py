# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline matched-filter noise operator for the exposed 537 follow-up.
Requires private 537 caches. No receiver decisions or panel execution.
"""
from pathlib import Path
import json
import os
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch
from hashlib import sha256
import numpy as np
from scipy.signal import correlate
from noise537 import WORK, DEST, run, root, grid, read, freeze, BANDS, warped
from noise518 import recover, sample
from prepare530 import compile_probe
from phase537 import source, shifted

OUT = Path('lock538')
CASES = [(5370503,(4,3),None),(5310204,(3,4),3),(5360503,(2,),None)]
# Use the actual generator, filter and matched filter. Unit white noise
# precedes audio filtering. The tone has period 16 at 9600 samples/s.
MAIN = r"""
int main(int argc,char** argv){
    appe::Config cfg;
    cfg.bp_lo_hz=450;
    cfg.bp_hi_hz=2550;
    for(int j=1;j<argc;++j){
        std::vector<double> x(64000);
        if(std::string(argv[j])=="impulse")x[9600]=1;
        else {
            appe::Rng rng(std::stoull(argv[j]),1);
            for(auto &v:x)v=rng.normal();
        }
        if(std::fwrite(x.data(),sizeof(double),x.size(),stdout)!=x.size())return 1;
        appe::run_biquads(appe::audio_filter(cfg,9600),x);
        auto y=to_baseband(x,9600,4);
        if(std::fwrite(y.data(),sizeof(cplx),y.size(),stdout)!=y.size())return 1;
    }
}
"""


def build():
    OUT.mkdir(mode=0o700,exist_ok=True)
    src = (WORK/'bench.cpp').read_text().split('namespace {',1)[0]+MAIN
    if not (OUT/'probe').exists():
        (OUT/'bench.cpp').write_text(src)
        for sub in ('channel','m110d'):
            if not (OUT/sub).exists():
                (OUT/sub).symlink_to((WORK/sub).resolve(),target_is_directory=True)
        compile_probe(OUT)
    assert (OUT/'bench.cpp').read_text()==src


def generate(seeds):
    out = subprocess.check_output([OUT/'probe',*map(str,seeds)])
    a = np.frombuffer(out,'f8').reshape(len(seeds),-1)
    return a[:,:64000],np.ascontiguousarray(a[:,64000:]).view('c16')


def parts(s,indices,resume):
    folder,prefix = source(resume)
    p = root/str(s)
    t,order,seed,digest,[expected] = json.loads((p/'receiver').read_text())
    assert t[6:9]==[450,2550,'dual']
    assert digest==sha256((p/'audio').read_bytes()).hexdigest()
    env = dict(PAYLOAD524=str(s),NOISE526=str(seed),SHIFT524='0')
    if resume is not None:
        tag,opts,expected = json.loads((folder/str(s)/'validated').read_text())
        old,pick,ok,_ = opts[str(resume)]
        assert ok and tag==digest
        env.update({f'PATCH530_{resume}':str(pick),f'VERIFY530_{resume}':str(old),
                    f'WEAK532_{resume}':'1'})
    base = DEST if s==5370503 else OUT
    out = base/str(s)
    out.mkdir(exist_ok=True)
    for j in range(2):
        tag = out/f'{j}.ok'
        if not tag.exists():
            assert base==OUT
            with TemporaryDirectory(dir=OUT) as tmp:
                with patch.dict(os.environ,**env,TRACE529=str(Path(tmp)/'grid'),PART537=str(j)):
                    sha,(_,_,[result]),_ = run(t,order,Path(tmp)/'audio',False,DEST/'probe')
                assert sha==digest and result==expected
                for i in indices:
                    (Path(tmp)/f'grid.{i}').replace(out/f'part{j}.{i}')
                tag.write_text(digest)
        assert tag.read_text()==digest
    raw,y = generate([seed])
    r = read(s)
    phase = (freeze((s,2,(3,4),None)) if s==5370503
             else json.loads((WORK/'phase.json').read_text())[str(s)])
    assert phase['sha']==digest
    for i in indices:
        z = grid(s,i,folder,prefix)
        clean,noise = [grid(s,i,base,f'part{j}').y for j in (0,1)]
        np.testing.assert_allclose(clean+noise,z.y,rtol=0,atol=1e-12)
        obs = noise[1]
        # Recover fractional position and de-rotation independently from
        # the isolated known noise sequence. Check all complex samples.
        a = np.zeros(len(obs)*2-1)
        a[::2] = abs(obs)**2-np.mean(abs(obs)**2)
        approx = correlate(abs(y[0])**2,a,mode='valid').argmax()
        pos,f = recover(y[0],obs,approx)
        assert abs(f-r.frequency)<1e-8
        tgrid = pos+2*np.arange(len(obs))
        unit = sample(y[0],f,tgrid)
        scale = np.vdot(unit,obs).real/np.vdot(unit,unit).real
        np.testing.assert_allclose(obs,scale*unit,rtol=0,atol=1e-8)
        yield i,z,clean[1],obs,pos,f,scale,raw[0],phase,r.frequency


def models(s,i,z,phase,freq):
    band,d = BANDS[phase['band']],phase['delay']
    for side in (0,1):
        if s==5360503:
            offset = phase['shifts'][str(i)][2+side]
            label = f'{s}_{i}_{int(8*offset)}'
            m = shifted(z,band,freq,d,offset)
        else:
            label = ('reverse' if s==5370503 else 'drift')+f'_{s}_{i}_{side}'
        with np.load(WORK/f'{label}.npz') as data:
            if s!=5360503:
                rate = float(data['ratio' if s==5370503 else 'rate'])
                m = warped(z,band,freq,d,rate,float(data['offset']))
            yield m,data['words'],data['scores'][:,0]


if __name__=='__main__':
    build()
    for case in CASES:
        for i,z,clean,obs,pos,f,scale,raw,phase,freq in parts(*case):
            print(case[0],i,len(obs),pos,f,scale,
                  [len(w) for _,w,_ in models(case[0],i,z,phase,freq)],flush=True)
