# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-selection held scores for a separately derived adjacent word."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from residual603i import ROOT, ramp, capture, instrument
from shadow603j import proposed, pack

CASES = [(29120114,1,19),(29120114,-1,16),(29120211,1,20),(29120211,-1,13),
         (29120107,1,0)]


def add_trace(out):
    src = out/'source'
    f = src/'m110d/appd_walsh.h'
    key = '        if(final603!=best.first)std::abort();'
    f.write_text(ramp.timing.b.once(f.read_text(),key,key+r'''
        const auto shadow = std::strtoull(std::getenv("EXTRA603"),nullptr,16);
        score(shadow,true);'''))
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread',
                    '-DM110D_WALSH_FING_THR=2.0','-I'+str(src),src/'probe.cpp',
                    '-o',out/'split'],check=True)


def evaluate(out,work,seed,arm,nerr,archive=None):
    bits,base,noise,start = ramp.fixture(out,work,seed)
    y = ramp.fourier(base,ramp.delay(len(base),start,arm))[0]+noise
    wave = work/'wave'
    if archive:
        y.tofile(wave)
        with np.load(archive) as saved:
            z = dict(saved)
    else:
        z = capture(out,work,y,allow_call=True)
    direction,word = proposed(z)
    tr = ramp.invoke(out/'split',wave,SINDRI_REC603='1',EXTRA603=f'{word:010x}')
    got = ramp.timing.b.parse_result(tr.stdout)
    assert got[:5]==[1,1,1,240,7] and z['calls'][0]==1
    assert np.array_equal(np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]),np.uint8)),z['delivered'])
    assert (bits!=z['delivered']).sum()==nerr and word==pack(bits[40:80])
    rows = [l.split() for l in tr.stderr.splitlines()]
    block, = [r[2] for r in rows if r[:2]==['Q603','1']]
    q, = [r for r in rows if r[:2]==['V603',block]]
    winner = pack(z['delivered'][40:80])
    assert int(q[5],16)==winner and (winner==word)==(nerr==0)
    scores = [r for r in rows if r[:2]==['Z603',block]]
    assert len(scores)==9 and all(r[7]==r[8] and int(r[7])>0 for r in scores)
    for start,w in zip((0,3,6),(int(q[4],16),winner,word)):
        assert [int(r[3]) for r in scores[start:start+3]]==[-1,0,1]
        assert all(int(r[2],16)==w for r in scores[start:start+3])
    grid = np.array([r[4:7] for r in scores],float).reshape(3,3,3)
    np.testing.assert_allclose(grid[:2,:,0].max(axis=1),np.array(q[6:8],float),rtol=0,atol=1e-12)
    margin = grid[2,:,2]-grid[1,:,2]
    assert np.isfinite(grid).all()
    print(seed,arm,direction,'full',grid[2,:,0].max(),grid[1,:,0].max(),
          'held margins',margin,flush=True)
    return bool(np.all(margin>0) if nerr else np.all(margin==0))


def test(out,archives=None):
    with TemporaryDirectory() as tmp:
        checks = [evaluate(out,Path(tmp),s,a,n,(archives or {}).get((s,a))) for s,a,n in CASES]
    print('consistent' if all(checks) else 'reject')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        out = Path(folder)
        ramp.build(ROOT,out)
        instrument(out)
        add_trace(out)
        test(out)
