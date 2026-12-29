"""Measure strict sign substitutions on each side of the 844 split."""
from array import array
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from content838 import controls
from edge844 import SEEDS, read, receive, require
from swap855 import changes, combine, decode, unpack
from verify831 import render


def trace(root,work,exe,data,prior,soft):
    path = work/'terms860.txt'
    path.unlink(missing_ok=True)
    history = []
    (file,accepted),stream,ok,_,flags,_ = receive(root,work,exe,data,soft_sink=history)
    raw = [list(map(int,l.split()[2:])) for l in path.read_text().splitlines()]
    require(len(raw)==2 and history==soft and [combine(v) for v in raw]==history[7:9],'inputs')
    u = sum(history[:22],[])
    require(ok==prior['ok'] and [j for j,v in enumerate(flags) if not v]==prior['failed']
            and decode(u)[:1920]==unpack(stream) and
            sorted(changes(unpack(stream),unpack(data)))==prior['errors'],'native')
    return raw,u,flags,(file,accepted)


def run(root,path,soft):
    rows = iter(read(path))
    logs = iter(read(soft))
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for seed in SEEDS:
            data,_,_,_ = render(root,work,seed)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            for name,pcm in controls(clean,seed,9):
                r = next(rows)
                require((seed,9,name,sha256(pcm.tobytes()).hexdigest())==
                        (r['seed'],r['shift'],r['arm'],r['pcm']),'fixture')
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                a,u,flags,file = trace(root,work,'modem_rx860',data,r['stock'],next(logs))
                b,_,other,file2 = trace(root,work,'trial860',data,r['gain'],next(logs))
                require(file==file2 and flags==other,'gates')
                mixed = [combine([-x if x*y<0 else x for x,y in zip(left,right,strict=True)])
                         for left,right in zip(a,b,strict=True)]
                old = set(r['stock']['errors'])
                for blocks in ((7,),(8,),(7,8)):
                    w = u[:]
                    for i in blocks:
                        w[180*i:180*(i+1)] = mixed[i-7]
                    errors = changes(decode(w)[:1920],unpack(data))
                    passing = sorted(j for j in errors if flags[((j//8+1)*8-1)//90])
                    print(seed,name,blocks,'stock',len(old),'errors',len(errors),
                          'new',len(errors-old),'removed',len(old-errors),'in passing',passing,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),*sys.argv[2:])
