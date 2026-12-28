"""C12800US adjacent-symbol measurements on disjoint draws. Scratch observer only."""
from pathlib import Path
import sys
import soft671 as base

CASES = [('clean' if k % 2 else 'noise', 7120100+k) for k in range(1, 5)]
LABELS = ('full', 'low', 'short', '90', '85', '80', '70')
EXTRA = r"""
      for (int s=0; s<256; ++s) {
        cd y=frames[0].y[s];
        int v=0;
        for (int k=0; k<6; ++k) v=2*v+(llr[6*s+k]<0);
        cd point=map_symbol(m.rate,v,scr[s]);
        double sep=1e9;
        for (int j=0; j<64; ++j) if (j!=v) {
          cd other=map_symbol(m.rate,j,scr[s]);
          sep=std::min(sep,std::norm(other-point));
          if (std::norm(y-other)+1e-9<std::norm(y-point)) std::abort();
        }
        cd err=y-point;
        std::fprintf(stderr," %.12g %.12g %.12g %.12g %.12g",
                     err.real(),err.imag(),point.real(),point.imag(),sep);
      }
"""
METRICS = """
        samples = soft[side][1792:]
        assert len(samples)==1280
        pairs = [samples[i:i+5] for i in range(0,len(samples),5)]
        for k,(u,v,p,q,sep) in enumerate(pairs):
            assert sep>0 and abs((p+u)**2+(q+v)**2-power[k])<1e-8
        events[side]['samples']=pairs
        events[side]['bad_symbols']=sorted(set(j//6 for j in bad))
"""


def run(repo, job):
    replace = base.replace_once
    base.TRACE = replace(base.TRACE, r'      std::fprintf(stderr,"\n");',
                         EXTRA+r'      std::fprintf(stderr,"\n");')
    base.COMPARE = replace(base.COMPARE, '1536+256', '1536+256+1280')
    base.DRIVER = replace(base.DRIVER, "('full','short','low','95','85','65','30','00')", repr(LABELS))
    base.DRIVER = replace(base.DRIVER, 'soft[side][1536:]', 'soft[side][1536:1792]')
    anchor = "        if label in ('full','short','low'):"
    base.DRIVER = replace(base.DRIVER, anchor, METRICS+anchor)
    base.CASES = [(f'{kind}/C12800US/hold{seed}',seed) for kind,seed in CASES]
    base.run(repo, job)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
