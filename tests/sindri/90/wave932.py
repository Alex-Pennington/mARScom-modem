"""Compare known 930 alternatives on the generated 48 kHz damage interval."""
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

import numpy as np

CASES = {
    9240101: [(), (653,656), (645,647,653,656), (645,647,649,653,656)],
    8080114: [(), (659,661), (661,), (659,661,663,666,667,670,671,672,675,679,680,681,684)],
}
PINS = {9240101:'3c55af74ea65614e8e92f338e0f4fe9c7f5eb03093b03cfac337361bbc965c68',
        8080114:'1619d5fb97afdf213f0829abda51a47437ecd857156612ed0fb0c10bed0919fc'}


def render(root,d,data,errors):
    bits = bytearray(data)
    for j in errors:
        bits[j//8] ^= 1<<(j%8)
    (d/'in').write_bytes(bits)
    subprocess.run([root/'tx','--mode','150S','--lead','0.5','--tail','1.0','in','out.wav'],
                   cwd=d,capture_output=True,check=True,timeout=60)
    with wave.open(str(d/'out.wav'),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,1,2)
        return f.readframes(f.getnframes())


def segment(pcm):
    return np.frombuffer(pcm,dtype='<i2')[254400:283200].astype(float)


def run(root,d):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    for seed,patterns in CASES.items():
        a = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        waves = [render(root,d,a.truth,e) for e in patterns]
        for label,pcm in core.signals(waves[0],a):
            if label=='pure':
                continue
            if label=='noise':
                assert core.sha(pcm)==PINS[seed]
            y = segment(pcm)
            costs = []
            for raw in waves:
                x = segment(raw)
                gain = (x@y)/(x@x)
                residual = y-gain*x
                cost = residual@residual
                assert gain>0 and np.isclose(cost,y@y-(x@y)**2/(x@x),rtol=1e-10,atol=.001)
                costs.append(cost)
            print(seed,label,'winner',np.argmin(costs),'costs minus truth',
                  [round(c-costs[0]) for c in costs])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp))
