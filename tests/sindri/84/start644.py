"""Capture isolated, native file-mode checkpoints for the 644 startup experiment."""
import array
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

from adverse629 import MARK, bits, digest, patch, scan
from inversion642 import require
from stage643 import instrument, TAGS

HASH = ('66375dce2701781b8dde951e6875b7ca489ef481e82dcddebdd769092ee3f068',
        '641b2c7b03e922bf525ae8847e7e0b078865d49c6f20287779063dec9cd75e34')
VOTES = [(35,36), (41,28), (84,8), (25,52), (80,7), (14,68)]


def build(src, out):
    s = out/'observe'
    shutil.copytree(src, s)
    h = s/'src/m110a/brain_decoder.h'
    a = '    std::vector<complex_t> pre_data_symbols;'
    t = patch(h.read_text(), a, a+'\n    std::vector<complex_t> prior644;')
    a = '        grid.advance(filtered, true);'
    h.write_text(patch(t, a, a+r'''
        long initial = 0;
        for (auto q : grid.steps()) {
            std::fprintf(stderr, "GRID %ld %ld %.9g %.9g\n",
                         q.frame,q.shift,q.rotation.real(),q.rotation.imag());
            if (!q.frame) initial = q.shift;
        }
        result.prior644.clear();
        for (int i=35; i>32; --i) {
            long ix = ds + initial - i*sps_;
            result.prior644.push_back(filtered.at(ix)*derotation(result,(ix-result.start_sample)/sps_));
        }
'''))
    rx = s/'api/modem_rx.cpp'
    a = '        for (auto& x : r.pre_data_symbols) x *= g;'
    t = patch(rx.read_text(), a, a+'\n        for (auto& x : r.prior644) x *= g;')
    a = '        std::vector<uint8_t> decoded = run_codec(equalized_symbols);'
    rx.write_text(patch(t, a, r'''
        vec630("pre",brain_result.preamble_symbols);
        vec630("ctx",brain_result.pre_data_symbols);
        vec630("prior",brain_result.prior644);
        std::fprintf(stderr,"DFE %d %d %d\n",block_frames_,dfe_data_step_,int(config_.use_nlms));
'''+a))
    instrument(s, out)
    # Compile the untouched implementation separately with the same output-only harness.
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src'),
                    str(src/'api/modem_rx.cpp'), str(out/'tree/test/rx/stream_vs_whole.cpp'),
                    '-o',str(out/'stock')], check=True)


def capture(out, tag, payload, seed, level):
    d = out/tag
    d.mkdir()
    (d/'payload').write_bytes(payload)
    env = dict(os.environ, SINDRI_630_STAGE=str(d/'v'))
    subprocess.run([str(out/'tx'),'--mode','150L','--lead','0.5','--tail','1.0',
                    str(d/'payload'),str(d/'tx.wav')],env=env,check=True,capture_output=True)
    raw = (d/'tx.wav').read_bytes()
    if level is not None:
        rng = random.Random(seed)
        sigma = 7000 * (8 / 10**(level/10))**0.5
        raw = raw[:44] + array.array('h', (max(-32768,min(32767,round(x+rng.gauss(0,sigma))))
                                          for x in array.array('h',raw[44:]))).tobytes()
    (d/'test.wav').write_bytes(raw)
    if tag.startswith('target'):
        require(digest(raw) == HASH[TAGS.index(tag)], 'input hash')
    ends = []
    for binary, prefix in [('stock','s'), ('rx','v')]:
        with (d/prefix).open('w') as log:
            subprocess.run([str(out/binary),'--dump',str(d/prefix),str(d/'test.wav')],
                           env=env,stdout=log,stderr=log,check=True,timeout=150)
        lines = (d/prefix).read_text().splitlines()
        end, = [x for x in lines if x.startswith('END ')]
        ends.append((end,(d/(prefix+'.whole.bin')).read_bytes()))
    require(ends[0] == ends[1], 'identity')
    exact = ends[0][1] == payload
    if level is None:
        require(exact and end.split()[3]=='1', 'clean')
    votes = next(x for x in lines if x.startswith('VOTES '))
    if tag in TAGS:
        require(tuple(map(int,votes.split()[1:])) == VOTES[TAGS.index(tag)], 'vote')
    require((d/'v.raw').read_bytes()==(d/'v.phase').read_bytes(), 'tracking')
    print(tag, digest(raw)[:12], exact, votes, end, [x for x in lines
          if x.startswith(('GRID ', 'ALIGN ', 'DFE '))], flush=True)


def panel(out):
    for j, group in enumerate(('target','g1','g2','h1','h2')):
        base = [0,6420101,6420102,6440101,6440102][j]
        payload = (random.Random(base).randbytes(200) if j else
                   (b'DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 '*4)[:200])
        require(scan(bits(payload)+MARK)==1600, 'marker')
        for level in ((-2,-1.75) if j<3 else (None,-2,-1.75)):
            capture(out, f'{group}_{level}', payload, base+1000 if j else 173208, level)


if __name__ == '__main__':
    require(sys.byteorder=='little' and __debug__, 'use little endian and assertions')
    src, out = (Path(x).resolve() for x in sys.argv[1:])
    out.mkdir(parents=True,exist_ok=False)
    build(src,out)
    panel(out)
