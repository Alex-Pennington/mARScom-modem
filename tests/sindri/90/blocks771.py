"""Check second-choice waveform support on already measured local bridge inputs."""
import array
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np
from taps767 import score
from arm770 import ARMS, BRIDGE, expected


def render(tx, folder, data):
    (folder/'in').write_bytes(data)
    subprocess.run([tx,'--mode','12800US','--out-rate','48000','--in','in','--out','tx.wav'],
                   check=True,cwd=folder,capture_output=True,timeout=30)
    with wave.open(str(folder/'tx.wav')) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(48000,1,2)
        return np.asarray(array.array('h',w.readframes(w.getnframes())),dtype=float)


def observe(x, arm, seed):
    if arm=='echo':
        x = x.copy()
        x[20:] += .25*x[:-20].copy()
    elif arm!='aligned':
        t = np.arange(-32,33)
        k = np.sinc(t-(.45 if arm=='delay' else -.45))*np.kaiser(65,8.6)
        x = np.convolve(x,k/k.sum(),'same')
    def clamp(y):
        return np.clip(np.rint(y),-32767,32767)
    def noise(offset,sigma):
        rng = random.Random(seed+offset)
        return np.array([rng.gauss(0,sigma) for _ in x])
    return clamp(clamp(clamp(x)+noise(9000000,900))+noise(37000000,4))


def run(tx, results):
    with TemporaryDirectory() as d:
        folder = Path(d)
        for i in (0,3,5):
            seed = BRIDGE[i]
            doc = json.loads((results/f'bridge/{i}/result.json').read_text())
            assert doc['task']==f'bridge/{i}' and doc['seed']==seed
            data = random.Random(seed).randbytes(240)
            source = render(tx,folder,data)
            assert sha256(source.astype('<i2')).hexdigest()==doc['source']
            for arm in ARMS:
                row = doc['rows'][arm]
                pcm = observe(source,arm,seed)
                assert sha256(pcm.astype('<i2')).hexdigest()==row['pcm']
                raw = bytearray(data)
                for j in row['errors']:
                    raw[j//8] ^= 1<<(j%8)
                assert row['clean'] and sha256(raw).hexdigest()==row['whole']==row['stream']
                stock = render(tx,folder,raw)
                scores = {}
                for group in (row['minima'][:48],row['minima'][48:]):
                    (m,j),(n,_) = sorted(group)[:2]
                    assert m<n
                    rival = raw.copy()
                    rival[j//8] ^= 1<<(j%8)
                    scores[j] = score(pcm,np.stack([stock,render(tx,folder,rival)]))
                old,previous = expected(seed,arm)
                assert old==set(row['errors'])
                tested = row['test']
                assert previous==(old ^ ({tested} if scores[tested]>0 else set()))
                assert abs(scores[tested]-sum(a-b for a,b,_,_ in row['segments']))<.001
                print(seed,arm,tested,*[f'{j}={v:.2f}' for j,v in scores.items()])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(x).resolve() for x in sys.argv[1:]))
