"""Paired truths for the single early 150S decision. No modem changes."""
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory

from check689 import changes, decode
from horizon842 import N, DELAY, encode, require, weights, witness, witnesses

PIN = '8441166b4dd64f29d19ceba52734959649945981'
SRC = 'third_party/m110-modem/src'
DRIVER = r"""
#include "modem/viterbi.h"
#include <iostream>
int main() {
    using V = m110a::ViterbiDecoder;
    V::Config cfg;
    if (cfg.traceback_length != 35) return 1;
    int length, value;
    while (std::cin >> cfg.traceback_length >> length) {
        V decoder(cfg);
        for (int i=0; i<length; ++i) {
            int a;
            if (!(std::cin >> a >> value)) return 2;
            int b = decoder.decode_soft(a,value);
            if (b >= 0) std::cout << b;
        }
        for (auto b : decoder.flush_decoder()) std::cout << int(b);
        std::cout << '\n';
    }
}
"""


def build(work):
    repo = Path(__file__).resolve().parents[3]
    archive = subprocess.check_output(['git','archive',PIN,SRC],cwd=repo)
    subprocess.run(['tar','-xf','-'],cwd=work,input=archive,check=True)
    exe = work/'twins'
    subprocess.run(['g++','-O2','-std=c++17','-I',work/SRC,'-x','c++','-','-o',exe],
                   input=DRIVER,text=True,check=True)
    return exe


def run(exe):
    w = weights(27)+[4,4]
    flips = set(witness(w,7,False))
    require(witnesses(w,DELAY)=={7} and not witnesses(w,DELAY+1),'boundary')
    n = len(w)//2
    seen = set()
    for seed in range(8430101,8430105):
        rng = Random(seed)
        original = [rng.randrange(2) for _ in range(n)]
        twin = [b^(i in flips) for i,b in enumerate(original)]
        for label,v in [('clean',[4]*len(w)),('gap',w)]:
            pair = [[(1-2*x)*31*y for x,y in zip(encode(bits),v,strict=True)]
                    for bits in (original,twin)]
            if label=='gap':
                require(min(changes(*pair))//2==42,'prefix')
            for u in pair:
                require(tuple(u) not in seen,'duplicate')
                seen.add(tuple(u))
            for depth in (35,36,n+1):
                data = ''.join(' '.join(map(str,[depth,n,*u]))+'\n' for u in pair)
                lines = subprocess.check_output([exe],input=data,text=True).splitlines()
                errors = []
                for line,u,truth in zip(lines,pair,(original,twin),strict=True):
                    bits = list(map(int,line))
                    require(len(bits)==n,'length')
                    if depth==35:
                        require(bits[:n-DELAY]==decode(u),'independent decoder')
                    errors.append(sorted(changes(bits[:N],truth[:N])))
                print(seed,label,depth,errors)
                expected = [[],[7]] if label=='gap' and depth==35 else [[],[]]
                require(sorted(errors)==expected,'localization')


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        run(build(Path(tmp)))
