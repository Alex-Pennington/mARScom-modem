"""Read 150S BPSK LLRs before truncation and independently align repeats."""
from hashlib import sha256
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from closed1013 import closest, encode, records
from fresh1003 import iq_bytes, receive, render
from quant1018 import PINS


def build(root, d, instrument=None):
    src = root/'third_party/m110-modem'
    for f, pin in PINS.items():
        assert sha256((src/f).read_bytes()).hexdigest() == pin
    for sub in ('src', 'api', 'm110a_rx'):
        shutil.copytree(src/sub, d/sub)
    h = d/'src/modem/soft_demapper.h'
    key = 'float llr = 2.0f * sym.real() / sigma2_;'
    assert h.read_text().count(key) == 1
    h.write_text('#include <cstdio>\n'+h.read_text().replace(key, key+r'''
        std::fprintf(stderr,"Q1019 %a\n", double(llr*scale_));'''))
    h = d/'src/modem/m110a_codec.h'
    key = 'coded_per_block = v.size();'
    assert h.read_text().count(key) == 1
    h.write_text(h.read_text().replace(key, key+r'''
            if (i == 0) {
                std::vector<int> index(block_size);
                for (int bit=0; (1<<bit)<block_size; bit++) {
                    auto labels=block;
                    for(int j=0;j<block_size;j++) labels[j]=(j>>bit)&1;
                    auto perm=interleaver_.deinterleave(labels);
                    for(int j=0;j<block_size;j++) index[j]|=int(perm[j])<<bit;
                }
                std::fprintf(stderr,"MAP1019");
                for (int j:index) std::fprintf(stderr," %d",j);
                std::fprintf(stderr,"\n");
            }'''))
    if instrument is not None:
        instrument(h)
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],cwd=d,check=True,timeout=240)
    return exe


def test(root, d, cache, instrument=None, observe=None):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    exe = build(root, d, instrument)
    for key, truth, v, rows in records(cache):
        if not key.endswith('-noise'):
            continue
        seed = int(key.split('-')[0])
        args = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        raw = next(raw for kind,raw in core.signals(render(root,d,args.truth,()),args) if kind=='noise')
        iq = iq_bytes(modem,d,raw)
        stock, _, payload, _ = receive(root/'rx',d,iq)
        traced, _, other, log = receive(exe,d,iq)
        assert stock == traced and payload == other
        lines = log.splitlines()
        raw = np.array([float.fromhex(s.split()[1]) for s in lines if s.startswith('Q1019 ')])
        mapping, = [[int(j) for j in s.split()[1:]] for s in lines if s.startswith('MAP1019 ')]
        assert sorted(mapping) == list(range(len(mapping)))
        assert 0 <= rows.size-len(raw) < len(mapping), (rows.size,len(raw),len(mapping))
        values = np.pad(raw, (0,rows.size-len(raw))).reshape(-1,len(mapping))[:,mapping]
        x = values.reshape(-1,4,2).transpose(0,2,1).reshape(-1,4)
        assert np.array_equal(np.clip(x,-127,127).astype(int),rows)
        signs = np.array([1-2*b for b in encode(truth)])
        if observe is not None:
            observe(seed, lines, raw, mapping, rows.size, signs, v)
        if seed == 10030101:
            control = x[:3840]*signs[:,None]
            continue
        rel = 2*v[:3840]*signs
        cost, bits = closest(rel[:,None],678,720,[1])
        idx = np.flatnonzero(list(encode([int(i in bits) for i in range(1920)])))
        assert cost == -12 and len(idx) == 18
        for name,y in [('control',control[idx]), ('target', x[idx]*signs[idx,None])]:
            print(name,'raw',2*y.sum(),'clipped',2*np.clip(y,-127,127).sum(),
                  'truncated',2*np.clip(y,-127,127).astype(int).sum())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        test(Path(sys.argv[1]).resolve(), Path(d), Path(sys.argv[2]))
