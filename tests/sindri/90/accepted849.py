"""Distinguish an accepted closed excursion from a short-history error."""
from array import array
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from check683 import read, require
from check689 import changes, decode
from low837 import inputs, render, receive
from margin845 import compare, build
from rival821 import encode


def unpack(data):
    return [x>>j&1 for x in data for j in range(8)]


def run(root,prior):
    old = {r['seed']:r for r in read(prior) if r['arm']=='scaled' and r['shift']==-6}
    require(sorted(old)==[8370101,8370102],'roster')
    rivals = set(old[8370102]['stock']['errors'])
    require(len(rivals)==16 and min(rivals)==641 and max(rivals)==667,'event')
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        exe = build(work)
        for seed,row in old.items():
            data,_,_,_ = render(root,work,seed)
            truth = unpack(data)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            _,_,pcm = next(inputs(clean,seed,[('scaled',-6)]))
            require(sha256(pcm.tobytes()).hexdigest()==row['pcm'],'pcm')
            with wave.open(str(work/'rx.wav'),'wb') as f:
                f.setparams((1,2,48000,0,'NONE','NONE'))
                f.writeframes(pcm.tobytes())
            base = encode(truth)
            alt = encode([x^(j in rivals) for j,x in enumerate(truth)])
            support = changes(base,alt)
            require(max(support)//2<=641+34,'closed by commitment')
            for arm,name in [('stock','rx'),('gain','trial')]:
                blocks = []
                (file,ok),stream,passed,_,flags,gates = receive(root,work,name,data,soft_sink=blocks)
                err = changes(unpack(stream),truth)
                ref = row[arm]
                require([ok,sorted(changes(unpack(file),truth))]==row['file'] and
                        passed==ref['ok']==1 and all(flags) and sorted(err)==ref['errors']
                        and abs(float(gates[7][4])-float(ref['q']))<1e-5,'prior')
                u = sum(blocks[:22],[])
                require(len(u)==3960 and decode(u)[:1920]==unpack(stream),'online')
                costs,sets = compare(exe,u,truth,err,641)
                delta = sum(u[j]*(alt[j]-base[j]) for j in support)
                print(seed,arm,'target gaps',costs,'same event',delta,'terms',len(support),
                      'errors',[(len(s),len(s-err),len(err-s)) for s in sets])


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
