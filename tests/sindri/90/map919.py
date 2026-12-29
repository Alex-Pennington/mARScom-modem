"""Enumerate nearest competitors for the first two 12800US label bits."""
from collections import Counter
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

PIN = '8441166b4dd64f29d19ceba52734959649945981'
CPP = r"""
#include "tables.h"
#include <cstdio>
int main() {
    for (auto z : appc::qam_points(appc::Rate::R12800))
        std::printf("%.17g %.17g\n",double(z.real()),double(z.imag()));
}
"""


def points(d):
    for name in ('tables.cpp','tables.h'):
        (d/name).write_bytes(subprocess.check_output(
            ['git','show',PIN+':third_party/m110b-appc/src/'+name]))
    exe = d/'points'
    subprocess.run(['g++','-std=c++17','-O2','-I',d,d/'tables.cpp','-x','c++','-',
                    '-o',exe],input=CPP.encode(),check=True)
    z = [complex(*map(float,s.split())) for s in subprocess.check_output([exe]).splitlines()]
    assert len(z) == len(set(z)) == 64
    return z


def nearest(z, i, y):
    dist = [(y.real-p.real)**2+(y.imag-p.imag)**2 for p in z]
    def group(mask):
        best = min(d for j,d in enumerate(dist) if (i^j)&mask)
        return best, {j for j,d in enumerate(dist) if (i^j)&mask and d == best}
    d0, a = group(32)
    d1, b = group(16)
    _, c = group(63)
    return d0,d1,a,b,c


def run(z):
    count = Counter()
    for i,y in enumerate(z):
        u,v,a,b,c = nearest(z,i,y)
        same = bool(a & b)
        nearest_joint = any(((i^j)&48) == 48 for j in c)
        both_only = i^48 in c
        equal32 = struct.pack('f',u) == struct.pack('f',v)
        count[nearest_joint,both_only,same,u==v,equal32] += 1
        if same:
            print(i,sorted(a & b),sorted(c),u)
    print(count)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(points(Path(tmp)))
