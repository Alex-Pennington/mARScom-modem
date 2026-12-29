"""Count native survivor decisions at release, then check the final prefix cost."""
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from agree922 import analyze, load
from metric916 import CPP, encode
from prefix918 import trace


def build(root,d):
    src = root/'third_party/m110-modem/src'
    code = (src/'modem/viterbi.h').read_text()
    before = '            return traceback_one();'
    assert code.count(before) == 1
    hook = r"""
            int ones = 0;
            for (int terminal=0; terminal < NUM_STATES; ++terminal) {
                int state = terminal;
                for (int k=int(history_.size())-1; k>0; --k)
                    state = history_[k][state].first;
                ones += history_.front()[state].second;
            }
            std::fputc(ones,stderr);
"""
    (d/'count.h').write_text(code.replace(before,hook+before))
    exe = d/'count'
    subprocess.run(['g++','-O2','-std=c++17','-I',d,'-I',src,'-x','c++','-','-o',exe],
                   input=CPP.replace('modem/viterbi.h','count.h').encode(),check=True)
    return exe


def run(exe,cache):
    for seed in (9240101,9240102):
        for name in ('intact','noise'):
            truth,v = load(cache/f'{seed}-{name}')
            out = subprocess.run([exe],input=struct.pack('4680b',*v),capture_output=True,
                                 check=True,timeout=30)
            assert len(out.stdout)==2340 and len(out.stderr)==2306
            ones = out.stderr[:1920]
            assert all(n<=64 for n in ones)
            bad,wait,late,_ = analyze(truth,v)
            assert bad == {i for i,x in enumerate(truth) if x != out.stdout[i]}
            assert set(wait) == {i for i,n in enumerate(ones) if 0<n<64}
            wrong = {i for i,n in enumerate(ones) if n==64*(1-truth[i])}
            assert wrong == bad-set(wait)
            _,log = trace(truth,v,targets=(653,656))
            cost,_,ties,edits = log[1919]
            assert set(edits) == wrong|late
            other = [b ^ (j in edits) for j,b in enumerate(truth)]
            delta = sum(2*x*(b-a) for x,a,b in zip(v,encode(truth),encode(other)))
            assert cost == delta
            print(seed,name,'wrong votes',[(j,64-ones[j] if truth[j] else ones[j])
                  for j in sorted(bad)],'open',len(wait),'prefix',cost,ties,edits)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(),Path(tmp)),Path(sys.argv[2]))
