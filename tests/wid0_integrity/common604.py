# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe common-symbol support before recovery. No receiver decisions change."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from draw603 import reduced
from flat_receipts import MANIFEST, image
from order523 import change, run
from pool_worker import score
from strong603 import bits

DEST = Path('common604')
TRACE = r'''
        if (!use_predict && nsym == 40) {
            std::fprintf(stderr,"W604 %d %.12g %d ",int(weak_block),bq,alt_wins);
            for(int bit:v) std::fputc('0'+bit,stderr);
            std::fputc(' ',stderr);
            for(int bit:refined) std::fputc('0'+bit,stderr);
            std::fputc('\n',stderr);
            if (v != refined) {
                std::vector<int> other(nbits);
                for (int j=0;j<40;j++) {
                    int state = 0;
                    for(int k=1;k<=6;k++) state |= refined[(j+40-k)%40] << (k-1);
                    int pair = code.out(state,refined[j]);
                    other[(2*j*ip->increment)%nbits] = pair&1;
                    other[((2*j+1)*ip->increment)%nbits] = (pair>>1)&1;
                }
                for(int j=0;j<40;j++){
                    int a = interleaved[2*j]*2+interleaved[2*j+1];
                    int b = other[2*j]*2+other[2*j+1];
                    std::fprintf(stderr,"S604 %d %d",a,b);
                    for(int o=0;o<NF;o++){
                        auto x=corr[j][4*o+a], y=corr[j][4*o+b];
                        std::fprintf(stderr," %d %a %a %a %a",int(used[j][o]),
                                     x.real(),x.imag(),y.real(),y.imag());
                    }
                    std::fputc('\n',stderr);
                }
            }
        }
'''


def build():
    shutil.copytree('order523', DEST, ignore=shutil.ignore_patterns('probe'))
    h = DEST/'m110d/appd_walsh.h'
    key = '        // Deep fades can leave a valid Short block boundary'
    h.write_text(change(h.read_text(), key, TRACE + key))
    subprocess.run(['g++', '-std=c++17', '-O2', '-pthread', '-static', '-s', '-ffp-contract=off',
                    '-Wl,--build-id=none', '-Icommon604', '-DM110D_WALSH_FING_THR=2.0',
                    DEST/'bench.cpp', '-o', DEST/'probe'], check=True)


def select(files):
    for order, suffix in enumerate(('arm64','x86_64'), 1):
        def batch(i):
            return json.loads(files[f'39-{suffix}/results/batch-{i:04d}.json'])[2]
        for i in range(648,675):
            for row in batch(i):
                if score(row) == 'WWW':
                    yield order, row
        # Independent of outcome of first pass. Four longest exact zero-call
        # controls at -3 dB on each platform, ties by ascending seed.
        pool = [r for i in range(1,648) for r in batch(i)
                if r[0][1] == -3 and score(r) == 'EEE' and r[2][0][5] == 0]
        for row in sorted(pool, key=lambda r: (-len(r[1]),r[0][0]))[:4]:
            yield order, row


def capture(root):
    files = image(root, MANIFEST)
    for order, row in select(files):
        t, truth, (a,b) = reduced(row)
        assert a == b and a[5] == 0 and a[3] == len(truth)*4
        with TemporaryDirectory() as tmp:
            _, replica, log = run(t, order, Path(tmp)/'wave', exe=DEST/'probe')
        if replica != reduced(row):
            raise ValueError(('mismatched replica', t[0]))
        words = []
        for line in log:
            if line.startswith('W604 '):
                _, weak, q, alt, first, second = line.split()
                words.append([first[-6:]+first[:-6],second[-6:]+second[:-6],[],float(q),int(alt)])
            if line.startswith('S604 '):
                words[-1][2].append(line.split()[1:])
        assert ''.join(w[1] for w in words)[:4*len(truth)] == bits(a[-1])
        assert all(len(w[2]) == (40 if w[0]!=w[1] else 0) for w in words)
        with (DEST/str(t[0])).open('x') as f:
            json.dump([bits(truth), words],f)
        print(t[0], score(row), len(words), sum(bool(w[2]) for w in words), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    build()
    capture(Path(sys.argv[1]))
