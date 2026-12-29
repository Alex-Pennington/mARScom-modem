"""Minimum paired frame replacements for the unmodified 150S score formula."""
from itertools import combinations
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from check677 import equivalent
from verify831 import render, receive, require


def bounds(stock,trial,keep):
    # Min total proxy error over exactly keep frames and exactly k replacements.
    # Each frame is omitted, retained, or replaced by its paired stock value.
    costs = {(0,0):0.}
    for a,b in zip(stock,trial,strict=True):
        following = costs.copy()
        for (n,k),v in costs.items():
            if n==keep:
                continue
            for j,term in ((k,b),(k+1,a)):
                key = n+1,j
                following[key] = min(following.get(key,math.inf),v+term)
        costs = following
    return [equivalent([costs[keep,k]/keep])-(3.25 if keep==26 else 0)
            for k in range(keep+1)]


def score(errors):
    return equivalent(errors),equivalent(sorted(errors)[:26])-3.25


def capture(root,work,name,data):
    path = work/'probe833.txt'
    path.unlink(missing_ok=True)
    result = receive(root,work,name,data)
    instrumented = receive(root,work,('modem_rx' if name=='rx' else name)+'833',data)
    require(result==instrumented,'native parity')
    file,bits,ok,wrong,flags,gates = result
    require(file==(data,1) and bits==data and ok==(name=='rx') and
            [i for i,x in enumerate(flags) if not x]==([] if ok else [7]),'831 baseline')
    sn = list(map(float,path.read_text().split()))
    require(len(sn)==36 and sn[-2:]==[-1,-1] and
            all(math.isfinite(v) and v>=0 for v in sn[:-2]),'frames')
    errors = [.5*math.erfc(math.sqrt(4*v)) for v in sn[:-2]]
    require(abs(max(score(errors))-float(gates[7][4]))<1e-5,'native score')
    return errors


def verify(stock,trial):
    full,trim = [bounds(stock,trial,k) for k in (34,26)]
    for k in range(3):
        # Exhaustively check both optima for every one- and two-frame choice.
        def options():
            for positions in combinations(range(34),k):
                mix = trial.copy()
                for j in positions:
                    mix[j] = stock[j]
                yield score(mix)
        for table,values in zip((full,trim),zip(*options()),strict=True):
            require(abs(table[k]-max(values))<1e-9,'enumeration')
    first = max(score(stock[:2]+trial[2:]))
    need = [next((i for i,q in enumerate(v) if q>=.5),None) for v in (full,trim)]
    print('scores',score(stock),score(trial),'worse',sum(a<b for a,b in zip(stock,trial)),
          'first',first,'best <=2',max(full[:3]+trim[:3]),'minimum',need)
    return max(full[:3]+trim[:3])>=.5


def run(root):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        passed = 0
        for seed in (8300101,8300102,8310101,8310102):
            data,x,_,_ = render(root,work,seed)
            with wave.open(str(work/'rx.wav'),'wb') as f:
                f.setparams((1,2,48000,0,'NONE','NONE'))
                f.writeframes(x.tobytes())
            stock,trial = [capture(root,work,name,data) for name in ('rx','trial')]
            print(seed,end=' ')
            passed += int(verify(stock,trial))
        print('two substitutions suffice',passed,'of 4')


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
