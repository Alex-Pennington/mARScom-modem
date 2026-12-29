"""Observe second-block symbol 38 and verify its realized payload decisions."""
from pathlib import Path
import sys

import soft671 as base
import trace763

TRACE = r"""
    if (f0 == 1) {
      const auto& f = frames[f0];
      std::fprintf(stderr, "S764 %d %.12g %.12g %d", variant,
                   double(f.y[38].real()), double(f.y[38].imag()),
                   int(!f.erased.empty() && f.erased[38]));
      for (auto v : llr) std::fprintf(stderr, " %.9g", double(v));
      std::fprintf(stderr, "\n");
    }
"""

COMPARE = """
        selected = [s for s in q.stderr.decode().splitlines()
                    if s.startswith('S764 '+str(burst['variant'])+' ')]
        if len(target)==120:
            assert not selected
            values = None
        else:
            line, = selected
            values = list(map(float,line.split()[2:]))
            assert len(values)==1539 and all(math.isfinite(z) for z in values)
        soft['stream' if '--stream-48k' in args else 'whole'] = values
"""

EXAMINE = """
        if len(target)==120:
            assert not bad and soft['whole'] is None
            print('short',a.seed,flush=True)
            return bad
        real,imag,erased,*llr = soft['whole']
        watch = 1768
        for i in range(384):
            j = i+1536
            truth = (target[j//8]>>(j%8))&1
            assert (llr[i]<0)==bool(truth^(j in bad))
        observed = llr[232]
        margin = observed*(-1 if (target[221]&1) else 1)
        print('tail',a.seed,arm,label,len(bad),int(watch in bad),margin,
              sum(abs(v)<abs(observed) for v in llr[:384]),
              sum(abs(v)==abs(observed) for v in llr[:384]),
              int(erased),real,imag,flush=True)
        return bad
"""


def run(repo,job,cache,log):
    base.TRACE = TRACE
    prefix,sep,_ = base.COMPARE.partition('        selected, =')
    assert sep
    base.COMPARE = prefix+COMPARE
    prefix,sep,rest = trace763.TRACE.partition("        llr = soft['whole']")
    assert sep
    _,sep,end = rest.partition('        return bad\n')
    assert sep
    trace763.TRACE = prefix+EXAMINE+end
    trace763.run(repo,job,cache,log)


def check(first,tail):
    expected = {}
    for row in first.read_text().splitlines():
        if row.startswith('trace '):
            _,s,k,label,count,*extra = row.split()
            expected[s,k,label] = (int(count),int('1768' in extra[-1].split(',')))
    assert len(expected)==24
    for row in tail.read_text().splitlines():
        if row.startswith('short ') and len(row.split())==2:
            assert expected.pop((row.split()[1],'short','intact'))==(0,0)
        if row.startswith('tail '):
            _,s,k,label,count,bad,margin,lower,same,erased,x,y = row.split()
            assert expected.pop((s,k,label))==(int(count),int(bad))
            assert 0<=int(lower)<384 and 1<=int(same)<=384-int(lower)
            assert int(erased) in (0,1)
            print(row)
    assert not expected


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
