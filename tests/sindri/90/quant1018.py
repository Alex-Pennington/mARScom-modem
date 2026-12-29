"""Check pinned BPSK truncation and bound two-site unquantized evidence."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from closed1013 import encode, records

PINS = {
    'src/modem/soft_demapper.h': '3d3e3bd6f2f28e02dcf589215429330ec82c8be5b450319c58ee9f0d82d32a94',
    'src/m110a/mode_config.h': '867de3ba0d78a47cd5a29cc6e6b68cf205a70a3d08077f35fc8504464935be0a',
    'api/modem_rx.cpp': '22c212ea8fc36c5c2d98069f3961c6cc98ffec4c07ebf6c7d45b99793abdcf82',
    'api/modem_config.h': '0d46c79e682d937f2b3973fa669664d7fa3427cb8c3b3d99e8521b47778e9b9b',
    'src/modem/m110a_codec.h': '7e77e63283aa447eac20c2e1fcb319c1315b81d2d8879d033ea616cba75dcc48',
    'm110a_rx/main.cpp': 'e13026e71056e5ccad413839827c9c3da10c47afb16f44223d89f507771c9a07',
}
CPP = """
#include <cstdint>
#include <cstdio>
#include "modem/soft_demapper.h"
int main(){
    m110a::SNRWeightedDemapperBPSK d;
    for(float db : {-10.f, 0.f, 10.f}){
        d.set_snr(db);
        for (int j=-120; j<=120; ++j) {
            float x=j/64.f;
            for(float y : {-1.f,1.f})
                std::printf("%d ", int(d.demap({x,y})));
        }
    }
}
"""


def check(root):
    src = root/'third_party/m110-modem'
    for f, pin in PINS.items():
        assert sha256((src/f).read_bytes()).hexdigest() == pin
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'probe'
        subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-I'+str(src/'src'),
                        '-x', 'c++', '-', '-o', exe], input=CPP.encode(), check=True)
        got = list(map(int, subprocess.check_output([exe]).split()))
    expect = [int(np.clip(25.4*scale*j/64, -127, 127))
              for scale in (.1, 1, 10) for j in range(-120, 121) for _ in range(2)]
    assert got == expect
    print('probe', len(got))


def bounds(row):
    assert np.all(abs(row) <= 127)
    low = -np.inf if -127 in row else int(row.sum()-(row <= 0).sum())
    high = np.inf if 127 in row else int(row.sum()+(row >= 0).sum())
    return low, high


def run(cache):
    for key, truth, v, rows in records(cache):
        signs = np.array([1-2*b for b in encode(truth)])
        sites = [1416, 1417]
        pairs = [bounds(rows[i]*signs[i]) for i in sites]
        print(key, pairs)
        if key == '10030102-noise':
            original = int(sum(v[i]*signs[i] for i in sites))
            upper = sum(b for _, b in pairs)
            assert original == -34 and upper == -31
            print('rival excess upper bound', -12+2*(upper-original))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
    run(Path(sys.argv[2]))
