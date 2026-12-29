"""Compare the tested tail rival with both blocks of native soft decisions."""
from pathlib import Path
import sys

import replay738
import soft671 as base
from shift656 import replace_once

TRACE = r"""
    if (f0 == 0 || f0 == 1) {
      std::fprintf(stderr,"S768 %d %d",variant,int(f0));
      for (auto v : llr) std::fprintf(stderr," %.9g",double(v));
      std::fprintf(stderr,"\n");
    }
"""

COMPARE = """
        values = []
        for frame in range(2):
            tag = f"S768 {burst['variant']} {frame} "
            line, = [s for s in q.stderr.decode().splitlines() if s.startswith(tag)]
            block = list(map(float,line.split()[3:]))
            assert len(block)==1536 and all(map(math.isfinite,block))
            values.extend(block)
        soft['stream' if '--stream-48k' in args else 'whole'] = values[:1920]
"""

DRIVER = """
fs = 48000
for arm in (['echo'] if a.seed==7660104 else ['aligned','advance','delay','echo']):
    with np.load(Path(cache)/f'{a.seed}-{arm}.npz',allow_pickle=False) as f:
        pcm = array.array('h',f['observed'].tolist())
        waves = f['templates']
    soft = {}
    raw,clean = decode(pcm)
    assert clean and soft['whole']==soft['stream']
    llr = soft['whole']
    assert all((v<0)==bool(raw[i//8]&(1<<(i%8))) for i,v in enumerate(llr))
    bad = [i for i,v in enumerate(llr) if (v<0)!=bool(a.truth[i//8]&(1<<(i%8)))]
    assert len(bad)==int(a.seed==7660103)
    m = np.abs(llr)
    tail, = np.flatnonzero(m[1536:]==min(m[1536:]))+1536
    assert tail==(1718 if bad else 1898)
    other = bytearray(raw)
    other[tail//8] ^= 1<<int(tail%8)
    for data,w in zip((raw,bytes(other)),waves,strict=True):
        rate,r = transmit(data,False)
        assert rate==fs and np.array_equal(r,w)
    j = bad[0] if bad else int(tail)
    frame = (j//1536)*1536
    region = m[frame:frame+1536]
    print('rank',a.seed,arm,len(bad),tail,j,m[j],int(np.argmin(m)),
          sum(m<m[j]),sum(m==m[j]),sum(region<m[j]),sum(region==m[j]),flush=True)
"""


def run(repo,job,cache):
    base.CASES = [(f'noise/C12800US/hold{s}',s) for s in (7660103,7660104)]
    base.TRACE = TRACE
    prefix,sep,_ = base.COMPARE.partition('        selected, =')
    assert sep
    base.COMPARE = prefix+COMPARE
    helper = replace_once(replay738.HELPER,'return errors, int(event','return payload, int(event')
    base.DRIVER = 'import numpy as np\ncache='+repr(str(cache))+'\n'+helper+DRIVER
    compile(base.DRIVER,'rank768','exec')
    base.run(repo,job)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
