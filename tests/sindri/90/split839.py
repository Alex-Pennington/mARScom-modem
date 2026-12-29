"""Shift a 36-frame loss by half a block. Keep both neighboring scores."""
from array import array
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

import content838 as base
from verify831 import render, require, receive

SEEDS = (8390101,8390102)
ARMS = ('scaled','pure','replacement')


def paired(root,work,seed,shift,name,pcm,data):
    gates = []
    def observe(*args):
        ref = receive(*args)
        gates.append([[float(v[4]),float(v[5])] for v in ref[5]])
        return ref
    # The 838 scaled reference is only relevant to the six-frame shifts.
    # Use the same scoring for all new inputs.
    saved = base.receive
    base.receive = observe
    try:
        r = base.compare(root,work,seed,shift,'new',pcm,data,{})
    finally:
        base.receive = saved
    require(len(gates)==2,'arms')
    r['arm'] = name
    for key,values in zip(('stock','gain'),gates,strict=True):
        r[key]['gates'] = values
    return r


def run(root,seeds=SEEDS,shifts=(-18,18)):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for seed in seeds:
            data,_,_,_ = render(root,work,seed)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            for shift in shifts:
                for name,pcm in base.controls(clean,seed,shift):
                    print(json.dumps(paired(root,work,seed,shift,name,pcm,data)),flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
