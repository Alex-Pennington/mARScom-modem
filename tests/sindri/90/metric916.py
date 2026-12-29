"""Replay only the 914 Viterbi inputs and compare two fixed code paths."""
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

CPP = r"""
#include <cstdio>
#include "modem/viterbi.h"
int main() {
    std::vector<m110a::soft_bit_t> soft(4680);
    static_assert(sizeof(soft[0]) == 1);
    while (std::fread(soft.data(),1,4680,stdin)==4680) {
        m110a::ViterbiDecoder dec;
        std::vector<uint8_t> bits;
        dec.decode_block(soft,bits,true);
        if (bits.size() != 2340) return 2;
        if (std::fwrite(bits.data(),1,bits.size(),stdout)!=bits.size()) return 3;
    }
}
"""


def build(src, d):
    exe = d/'replay'
    subprocess.run(['g++','-O2','-std=c++17','-I',src/'third_party/m110-modem/src',
                    '-x','c++','-','-o',exe], input=CPP.encode(),check=True,timeout=60)
    return exe


def read(cache, name):
    data = (cache/name).read_bytes()
    truth = [(b >> j) & 1 for b in data[:240] for j in range(8)]
    return truth, struct.unpack('4680b', data[240:])


def encode(bits):
    state = 0
    for bit in bits:
        state = (state >> 1) | (bit << 6)
        for g in (0x5b,0x79):
            yield (state & g).bit_count() & 1


def contrast(truth):
    # Byte 82, MSB-first 658/660 -> decoder indices 661/659.
    rival = truth[:]
    for j in (659,661):
        rival[j] ^= 1
    return {i: 2 if x == 0 else -2
            for i,(x,y) in enumerate(zip(encode(truth),encode(rival),strict=True)) if x != y}


def replay(exe, truth, rows):
    data = b''.join(struct.pack('4680b', *v) for v in rows)
    out = subprocess.run([exe],input=data,capture_output=True,check=True,timeout=60).stdout
    assert len(out) == 2340*len(rows) and set(out) <= {0,1}
    return [sorted(j^7 for j,x in enumerate(truth) if out[2340*i+j] != x)
            for i in range(len(rows))]


def limit(v, cap, mask):
    return [max(-cap,min(cap,x)) if i in mask else x for i,x in enumerate(v)]


def run(exe, cache):
    for name,cap in [('noise',96),('intact',89)]:
        truth, v = read(cache,name)
        diff = contrast(truth)
        first = set(range(1260,1350))
        assert diff.keys() <= first
        changed = {i for i in first if abs(v[i])>cap}
        assert len(changed) == (33 if name == 'noise' else 90)
        joint = changed.intersection(diff)
        masks = [set(),first,set(range(1350,1440)),joint,first-joint]
        rows = [limit(v,cap,m) for m in masks]
        errors = replay(exe,truth,rows)
        assert errors[:3] == [[],[658,660] if name == 'noise' else [],[]]
        print(name, 'differing',len(diff),'clipped',len(joint))
        print('local contributions',[(i-1260,d*v[i],d*rows[1][i]) for i,d in diff.items()])
        for m,row,bad in zip(masks,rows,errors,strict=True):
            print(len(m & changed),sum(d*row[i] for i,d in diff.items()),bad)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(),Path(tmp)),Path(sys.argv[2]))
