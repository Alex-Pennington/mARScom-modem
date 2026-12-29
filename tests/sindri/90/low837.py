"""Offline causal power diagnostic. Never switch the equalizer or its gates."""
from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
import wave

from verify831 import render, receive, require

SEEDS = (8370101,8370102)
ARMS = (('intact',0),('clip',-6),('scaled',-6),('clip',6),('scaled',6))
STOP = 21*36  # complete payload blocks only


def make(clean,seed,shift):
    x = clean[:]
    rng = random.Random(seed+9000000)
    start = 24000+28800+(252+shift)*800
    for j in range(start,start+28800):
        x[j] = min(32767,max(-32767,round(x[j]+rng.gauss(0,32000))))
    return x,start


def inputs(clean,seed,arms):
    for name,shift in arms:
        if name=='intact':
            yield name,shift,clean
            continue
        x,start = make(clean,seed,shift)
        require(name in ('scaled','clip'),'arm')
        if name=='scaled':
            for j in range(start,start+28800):
                x[j] = round(x[j]*.16)
        yield name,shift,x


def measure(root,work,data,pcm):
    with wave.open(str(work/'rx.wav'),'wb') as f:
        f.setparams((1,2,48000,0,'NONE','NONE'))
        f.writeframes(pcm.tobytes())
    trace = work/'trace837.txt'
    trace.unlink(missing_ok=True)
    ref = receive(root,work,'trial',data)
    require(ref==receive(root,work,'trace837',data),'trace parity')
    file,bits,ok,wrong,flags,gates = ref
    frames = {}
    for line in trace.read_text().splitlines():
        a,b,j,v = line.split()
        require(int(a)<=int(j)<int(b) and math.isfinite(float(v)),'range')
        frames.setdefault(int(j),(int(a),int(b),float(v)))
    require(list(frames)[:STOP]==list(range(STOP)),'frame coverage')
    return dict(pcm=sha256(pcm.tobytes()).hexdigest(),frames=list(frames.values())[:STOP],
                stream=[ok,wrong],file=[file[1],sum((a^b).bit_count() for a,b in
                zip(data,file[0],strict=True))],failed=[i for i,v in enumerate(flags) if not v])


def capture(root,seeds,arms,generator=inputs):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for seed in seeds:
            data,baseline,start,end = render(root,work,seed)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            require(make(clean,seed,0)[0]==baseline,'generator')
            for name,shift,pcm in generator(clean,seed,arms):
                row = measure(root,work,data,pcm)
                print(json.dumps(dict(seed=seed,arm=name,shift=shift,**row)),flush=True)


if __name__=='__main__':
    capture(Path(sys.argv[1]).resolve(),SEEDS,ARMS)
