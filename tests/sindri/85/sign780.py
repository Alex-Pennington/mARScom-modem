"""Compare unchanged power under two polarity changes on the landed receiver."""
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from smooth779 import driver as smooth
from state776 import once
import trio775


def driver():
    s = smooth()
    start = s.index('                int t=j-4')
    end = s.index('                double z=0;', start)
    s = s[:start] + s[end:]
    return once(s, '                x[j]=float(gain*x[j]+sigma*z);', '''
                const float original=float(x[j]+sigma*z);
                const int t=j-4*(kSyncLen+kModeBlockLen+208);
                bool flip=condition==1 || (condition==2 && t>=0 && t<64);
                x[j]=flip ? -original : original;
                if(x[j]*x[j]!=original*original) return 10;''')


def observe(root, seed, blank, condition):
    for gap in (31200,0):
        args = [seed,480,blank,gap,1,condition]
        lines = subprocess.check_output([root/'trio',*map(str,args)],text=True,timeout=120).splitlines()
        assert len(lines)==3
        for arm,line in enumerate(lines):
            i,join,end,errors,metric,floor,clean,payload=line.split()
            assert int(i)==arm and (int(join)<float(end))==(gap==0)
            if gap and not arm:
                reference=payload,clean
                assert len(payload)==960
            if int(errors)>=0:
                assert (payload,clean)==reference
                assert (0.45<=float(metric)<0.82) if blank else float(metric)>=0.82
                if condition!=2:
                    assert int(errors)==0 and clean=='1'
            else:
                assert not gap and errors=='-1' and payload=='-' and clean=='0'
            print(seed,blank,condition,join,end,i,errors,metric,floor,clean,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with patch.object(trio775,'SOURCE',driver()):
            trio775.build(Path(sys.argv[1]).resolve(),root)
        for seed in (7800201,7800202):
            for blank in (0,64):
                for condition in (0,1,2):
                    observe(root,seed,blank,condition)
