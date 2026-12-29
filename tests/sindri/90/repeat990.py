"""Capture four 150S repeats from a temporary 903 tree. Keep traces outside Git."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from neighbor982 import signal
from quarter957 import iq_bytes, observe, packed, receive
from signs989 import flip, read, sites, supports
from support988 import PINS


def observer(root, d):
    src = root/'third_party/m110-modem'
    for sub in ('src','api','m110a_rx'):
        shutil.copytree(src/sub,d/sub)
    path = d/'src/modem/m110a_codec.h'
    assert sha256(path.read_bytes()).hexdigest() == (
        '7e77e63283aa447eac20c2e1fcb319c1315b81d2d8879d033ea616cba75dcc48')
    anchor = 'coded_per_block = v.size();'
    code = path.read_text()
    assert code.count(anchor) == 1
    path.write_text('#include <cstdio>\n'+code.replace(anchor,anchor+r'''
            auto copies990 = interleaver_.deinterleave(block);
            std::fprintf(stderr,"R990");
            for (auto x : copies990) std::fprintf(stderr," %d",int(x));
            std::fprintf(stderr,"\nC990");
            for (auto x : v) std::fprintf(stderr," %d",int(x));
            std::fprintf(stderr,"\n");'''))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],cwd=d,check=True,timeout=240)
    return exe


def unpack(buf, expected):
    x = np.frombuffer(buf,dtype=np.int8).astype(np.int32)
    assert len(x) == 4*len(expected) == 18720
    rows = x.reshape(-1,4,2).transpose(0,2,1).reshape(-1,4)
    assert np.array_equal(np.clip(rows.sum(axis=1),-127,127),expected)
    return rows


def capture(root, d, held, cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = observer(root,d)
    for seed,pins in PINS.items():
        for i,pin in enumerate(pins):
            key = f'{seed}-{i}'
            truth,v = read(held,key)
            y,_,_,digest = signal(core,root,d,key,truth)
            assert digest == pin
            iq = iq_bytes(modem,d,y.astype('<i2').tobytes())
            _,fields,raw,log = receive(exe,d,iq)
            assert fields['success'] == fields['eom'] == '1'
            assert raw == packed(observe(v,1920)[0])
            def collect(tag):
                return [int(x) for s in log.splitlines() if s.startswith(tag)
                        for x in s.split()[1:]]
            assert tuple(collect('C990 ')) == v
            buf = np.array(collect('R990 '),dtype=np.int8).tobytes()
            unpack(buf,v)
            with (cache/key).open('xb') as out:
                out.write(buf)
            print(key,'verified',flush=True)


def analyze(held,cache):
    masks = supports(held)
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            truth,v = read(held,key)
            rows = unpack((cache/key).read_bytes(),v)
            sums = rows.sum(axis=1).tolist()
            for label,mask in zip('AB',masks,strict=True):
                rival = flip(truth,mask)
                old = sites(truth,rival,v[:3840])
                wide = sites(truth,rival,sums[:3840])
                zero = [(j,rows[j].tolist()) for j in old if not v[j]]
                print(key,label,sum(old.values()),sum(wide.values()),
                      sum(abs(sums[j])>127 for j in old),zero)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, held, cache = [Path(s).resolve() for s in sys.argv[1:4]]
    if sys.argv[4:] == ['capture']:
        with TemporaryDirectory() as tmp:
            capture(root,Path(tmp),held,cache)
    analyze(held,cache)
