# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic attribution only. Sample the clean waveform at native noisy
tracking states, without changing a single native decision or mask."""
import os
import shutil
import subprocess
from pathlib import Path
import numpy as np
from native516 import folder, fixture, sub
from boundary519 import gain, partial, cases, capture, read, inputs, decide
from own519 import weights, terms

root = Path('clean519')
targets = [partial, cases[2], gain, cases[3]]


def build():
    shutil.copytree('native516',root,ignore=shutil.ignore_patterns(
        'private','profile*','probe','*.o'))
    (root/'private').mkdir(mode=0o700)
    header = root/'m110d/appd_walsh.h'
    s = header.read_text()
    at = '        std::vector<std::array<cplx, NF * 4>> corr(nsym);'
    s = sub(s,at,at+'\n        auto clean_corr = corr;')
    at = '            for (size_t k = 0; k < A.size(); ++k) corr[i][k] = A[k] * compensate;'
    s = sub(s,at,at+r"""
            if (use_clean) std::abort();
            use_clean = true;
            walsh_corr_rake(in, pos + (long)i * kWalshLen, off, alt,
                            clean_corr[i].data(), wr, tau);
            use_clean = false;
            for (auto& x : clean_corr[i]) x *= compensate;
""")
    at = '            for(auto& a:used)emit(a);'
    s = sub(s,at,at+r"""
            for(auto& a:clean_corr)emit(a);
""")
    header.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iclean519',
                    '-DM110D_WALSH_FING_THR=2.0','clean519/bench.cpp',
                    '-o','clean519/probe'], check=True)


def get_clean(t,i):
    dest = root/'private'/folder(t).name
    if not dest.exists():
        dest.mkdir(mode=0o700)
        env = {k:v for k,v in os.environ.items() if not k.endswith(
            ('479','510','511','512','513','514','515','516'))}
        env.update(FADE479=str(t[1]),NOISE479=str(t[2]),OUT516='1')
        result = subprocess.run([(root/'probe').resolve(),str(t[0]),'short',
            str(t[3]),'-75','-20','.5','-6','300','2700','single','0'],
            cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=180)
        truth,out = result.stdout.splitlines()
        assert truth==fixture(t[0]) and out.split()[1:5]==['1','1','1','360']
    original = sorted(folder(t).glob('block-*'))
    assert original and [p.name for p in original]==sorted(p.name for p in dest.glob('block-*'))
    for p in original:
        record = (dest/p.name).read_bytes()
        old = p.read_bytes()
        assert record.startswith(old) and len(record)==len(old)+40*15*4*16
    data = (dest/f'block-{i}').read_bytes()
    return np.frombuffer(data[-40*15*4*16:],'c16').reshape(40,15,4)


def effects(corr, clean, used, rival, exact):
    idx = np.arange(40)
    scale = np.sum(abs(corr[used])**2)
    w = weights()[0]

    def score(train, evaluate):
        def fit(word):
            g = w @ train[idx,:,word]
            cross = 2*(evaluate[idx,:,word]*g.conj()).real
            return ((cross-abs(g)**2)*used).sum(1)/scale
        return fit(exact)-fit(rival)

    observed = score(corr,corr)
    np.testing.assert_allclose(observed,terms(corr,used,rival,exact)[-1,0],
                               atol=1e-12,rtol=0)
    gap = observed.sum()
    # Gains are fixed during evaluation swaps. Replace a single training
    # interval separately and jointly, always retaining the same denominator.
    eval_only = gap+score(corr,clean)-observed
    training, joint = [], []
    for j in idx:
        mix = corr.copy()
        mix[j] = clean[j]
        training.append(score(mix,corr).sum())
        joint.append(score(mix,mix).sum())
    np.testing.assert_allclose(joint,eval_only+training-gap,atol=1e-12,rtol=0)
    print('noisy, clean training, clean evaluation, both',
          np.round([gap,score(clean,corr).sum(),score(corr,clean).sum(),
                    score(clean,clean).sum()],8).tolist())
    k = observed.argmin()
    for label, values in zip(('training','evaluation','both'),(training,eval_only,joint)):
        values = np.asarray(values)
        print(label,'original worst',int(k),round(float(values[k]),8),
              'min/max',int(values.argmin()),round(float(values.min()),8),
              int(values.argmax()),round(float(values.max()),8),
              'sign flips',np.flatnonzero(values*gap<0).tolist(),flush=True)


def audit(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    j,_,_ = decide(inputs(z),adj,native)
    exact = np.flatnonzero(z.errors[:-1]==0).item()
    rival = j if j!=exact else z.ini
    clean = get_clean(t,i)
    print(t[2],i,'rival errors',int(z.errors[rival]),flush=True)
    effects(native[2],clean,native[3],z.d[rival],z.d[exact])


if __name__=='__main__':
    if not (root/'probe').exists():
        build()
    for key, block in targets:
        audit(key, block)
