"""Check corrected cluster #91 first-burst interpretation on truth only. No decodes."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

MODEM = '8441166b4dd64f29d19ceba52734959649945981'
CLUSTER = '00290b66d9d4b460590a312758da4ee837e71485'


def read(repo, rev, path, digest):
    raw = subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(path)
    return raw.decode()


def run(repo,cluster):
    common = read(cluster,CLUSTER,'workloads/marscom-modem/tyr-85-main99-arm64/common.py',
                  '0a715c34091b10e47c65b64fd632ec40579826f5e8691d230a01047f258969a6')
    receiver = read(repo,MODEM,'third_party/m110b-appc/src/appc_rx.cpp',
                    '1a3c4eac986314154f1fc280c6ef666acb9fd0c8f871d12134b81a867bc76b58')
    start = receiver.index('long find_eom(')
    fragment = receiver[start:receiver.index('\n}',start)+2]
    program = r"""
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
constexpr uint32_t kEom = 0x4B65A5B2u;
""" + fragment + r"""
int main() {
    int n;
    while (std::scanf("%d",&n)==1) {
        std::vector<uint8_t> bits;
        for (int i=0; i<n; ++i) {
            unsigned x;
            if (std::scanf("%2x",&x)!=1) return 2;
            for (int k=0;k<8;k++) bits.push_back((x>>k)&1);
        }
        for (int k=31;k>=0;k--) bits.push_back((kEom>>k)&1);
        bits.resize(2*6912,0);
        if (find_eom(bits,0,6912)!=8*n) return 3;
        bits.resize(6912);
        if (find_eom(bits,0,6912)!=-1) return 4;
    }
}
"""
    ns = {}
    exec(common,ns)
    seen,ratios,lines = set(),[],[]
    marker = bytes.fromhex('d2a6a54d')
    for key,(_,_,_,count) in ns['panels'].items():
        for i in range(count):
            seed = ns['jobs'][key][1]+i
            assert seed not in seen
            seen.add(seed)
            for earlier in (False,True):
                payload = ns['first_payload'](seed,earlier)
                assert 864<len(payload)<1724
                if earlier:
                    first = payload[:864]
                    assert first.count(marker)==1
                    suffix = first[first.index(marker)+4:]
                    ratios.append(sum(x.bit_count() for x in suffix)/(8*len(suffix)))
                lines.append(f'{len(payload)} {payload.hex()}\n')
    assert len(seen)==len(ratios)==376 and min(ratios)>.25
    with TemporaryDirectory() as temp:
        binary = Path(temp)/'check'
        subprocess.run(['g++','-std=c++17','-O2','-x','c++','-','-o',binary],
                       input=program,text=True,check=True)
        subprocess.run([binary],input=''.join(lines),text=True,check=True)
    print(len(lines),'truth endings, embedded suffix one fractions',min(ratios),max(ratios))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*sys.argv[1:])
