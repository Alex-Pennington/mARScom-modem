# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate additive noise at the original locked coordinates, on one exposed miss.
The decoder always sees the original input. Only the extra grid logger changes.
"""
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import os
import shutil
import numpy as np
from clock537 import WORK, change, compile_probe, run, root
from phase537 import grid, freeze, BANDS, read
from drift537 import measure, warped
from refit536 import quadratic, refits, word, unpack, held, fixed
from project532 import project

DEST = Path('noise537')


def build():
    DEST.mkdir(mode=0o700,exist_ok=True)
    if (DEST/'probe').exists():
        return
    for sub in ('channel','m110d'):
        shutil.copytree(WORK/sub,DEST/sub,dirs_exist_ok=True)
    src = (WORK/'bench.cpp').read_text()
    key = '#include "m110d/appd_rx.h"'
    src = change(src,key,'''inline std::vector<std::complex<double>> parts537[2];
inline int channel537=-1;
''' + key)
    key = '    bool replay=std::string(argv[13])=="read";'
    src = change(src,key,'''    auto noiseless = cfg;
    noiseless.snr_db = std::numeric_limits<double>::infinity();
    appe::Stats scratch;
    auto clean = appe::apply(burst(payload,0),kSampleRate,noiseless,scratch);
    if(clean.size()!=audio.size())std::abort();
    parts537[0] = to_baseband(clean,kSampleRate,4);
    for(size_t k=0;k<audio.size();++k)clean[k]=audio[k]-clean[k];
    parts537[1] = to_baseband(clean,kSampleRate,4);
''' + key)
    (DEST/'bench.cpp').write_text(src)
    rx = DEST/'m110d/appd_rx.h'
    key = '    cplx at(double n) const {'
    rx.write_text(change(rx.read_text(),key,key+'''
        const auto& y_ = channel537<0 ? this->y_ : parts537[channel537];'''))
    h = DEST/'m110d/appd_walsh.h'
    body = h.read_text()
    k = body.index('inline void grid529(')
    prefix,gridcode = body[:k],body[k:]
    key = '    std::vector<std::vector<cplx>> received(alignments);'
    gridcode = change(gridcode,key,'    channel537=std::atoi(std::getenv("PART537"));\n'+key)
    key = '    long index=(block-in.start_sym)/(40*kWalshLen);'
    gridcode = change(gridcode,key,'    channel537=-1;\n'+key)
    h.write_text(prefix+gridcode)
    compile_probe(DEST)


def capture(s):
    p = root/str(s)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    assert sha==sha256((p/'audio').read_bytes()).hexdigest() and t[8]=='dual'
    out = DEST/str(s)
    out.mkdir(exist_ok=True)
    for part in (0,1):
        tag = out/f'{part}.ok'
        if not tag.exists():
            with TemporaryDirectory(dir=DEST) as tmp:
                base = Path(tmp)
                with patch.dict(os.environ,PAYLOAD524=str(s),NOISE526=str(noise),SHIFT524='0',
                                TRACE529=str(base/'grid'),PART537=str(part)):
                    digest,(_,_,[result]),_ = run(t,order,base/'audio',False,DEST/'probe')
                assert sha==digest and result==stock
                for i in (3,4):
                    (base/f'grid.{i}').replace(out/f'part{part}.{i}')
                tag.write_text(sha)
        assert tag.read_text()==sha


def audit():
    s = 5370503
    build()
    print('binary',sha256((DEST/'probe').read_bytes()).hexdigest(),flush=True)
    capture(s)
    case = (s,2,(3,4),None)
    phase = freeze(case)
    fits = measure(case,phase)
    r = read(s)
    for i in (3,4):
        z = grid(s,i,root,'stock')
        clean,noise = [grid(s,i,DEST,f'part{j}').y for j in (0,1)]
        np.testing.assert_allclose(clean+noise,z.y,atol=1e-12,rtol=0)
        print('block',i,'component dB',round(20*np.log10(np.linalg.norm(clean[1])/np.linalg.norm(noise[1])),3),
              'closure',np.max(abs(clean+noise-z.y)),flush=True)
        for side,f in enumerate(fits):
            saved = np.load(WORK/f'reverse_{s}_{i}_{side}.npz')
            m = warped(z,BANDS[phase['band']],r.frequency,phase['delay'],
                       f['ratio'],f['offsets'][str(i)])
            m.y = np.stack([clean[1],clean[1]+.5*noise[1],z.y[1]])
            lists = [project(m,j)[0] for j in range(3)]
            ref = (root/str(s)/'reference').read_text()
            truth = word(unpack(ref)[40*i:40*(i+1)])
            print('side',side,'projected truth',[truth in ws for ws in lists],flush=True)
            words = np.unique(np.r_[saved['words'],truth])
            scores = [fixed(m,words,held(m,4)),quadratic(m,words),refits(m,words,4)]
            for j,v in enumerate(scores):
                original = v[np.searchsorted(words,saved['words']),2]
                np.testing.assert_allclose(original,saved['scores'][:,j],atol=1e-10,rtol=0)
                a = v[words==truth][0]
                print(j,'ranks',1+(v>a+1e-10).sum(0),'margin',
                      np.round(1000*(a-v[words!=truth].max(0)),3),flush=True)


if __name__=='__main__':
    audit()
