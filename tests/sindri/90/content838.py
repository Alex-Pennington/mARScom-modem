"""Same power, different information. Run the pinned binaries off pool."""
from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
import wave

from check837 import SEEDS, low, read, require
from low837 import inputs, render, receive


def controls(clean,seed,shift):
    _,_,scaled = next(inputs(clean,seed,[('scaled',shift)]))
    start = 52800+(252+shift)*800
    stop = start+28800
    energy = lambda v: sum(x*x for x in v)
    target = energy(scaled[start:stop])
    yield 'scaled',scaled
    rng = random.Random(seed+9000000)
    for name,source in [('pure',clean[start:stop]),('replacement',[rng.gauss(0,32000) for _ in range(28800)])]:
        factor = math.sqrt(target/energy(source))
        pcm = clean[:]
        pcm[start:stop] = array('h',(round(factor*x) for x in source))
        require(abs(energy(pcm[start:stop])/target-1)<.0001,'level')
        yield name,pcm


def compare(root,work,seed,shift,name,pcm,data,old):
    with wave.open(str(work/'rx.wav'),'wb') as f:
        f.setparams((1,2,48000,0,'NONE','NONE'))
        f.writeframes(pcm.tobytes())
    path = work/'trace837.txt'
    path.unlink(missing_ok=True)
    baseline = receive(root,work,'rx',data)
    trial = receive(root,work,'trace837',data)
    digest = sha256(pcm.tobytes()).hexdigest()
    file,accepted = baseline[0]
    require(trial[0]==baseline[0],'file drift')
    powers = {}
    for line in path.read_text().splitlines():
        a,b,j,v = line.split()
        powers.setdefault(int(j),(int(a),int(b),float(v)))
    frames = [powers[i] for i in range(756)]
    hits = low(frames)
    if name=='scaled':
        ref = old.pop(digest)
        require(ref['frames']==[list(v) for v in frames] and
                ref['stream']==list(trial[2:4]) and ref['shift']==shift and ref['seed']==seed,'837')
    def errors(bits):
        return [i*8+k for i,(a,b) in enumerate(zip(data,bits,strict=True))
                for k in range(8) if (a^b)>>k&1]
    def describe(result):
        _,bits,ok,wrong,flags,gates = result
        err = errors(bits)
        require(len(err)==wrong,'bit errors')
        # Native release lengths are floor(90*b/8) at each boundary.
        bad = sorted({((j//8+1)*8-1)//90 for j in err})
        return dict(ok=ok,errors=err,passed=[j for j in bad if flags[j]],
                    failed=[j for j,f in enumerate(flags) if not f],q=gates[7][4])
    return dict(seed=seed,shift=shift,arm=name,pcm=digest,hits=hits,
                stock=describe(baseline),gain=describe(trial),file=[accepted,errors(file)])


def run(root,prior):
    old = {r['pcm']:r for r in read(prior) if r['arm']=='scaled'}
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for seed in SEEDS:
            data,_,_,_ = render(root,work,seed)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            for shift in (-6,6):
                for name,pcm in controls(clean,seed,shift):
                    print(json.dumps(compare(root,work,seed,shift,name,pcm,data,old)),flush=True)
    require(not old,'missing scaled pair')


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
