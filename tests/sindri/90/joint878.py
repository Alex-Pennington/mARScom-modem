"""Known positions only. No search or modification of received bytes."""
from hashlib import sha256
from itertools import product
import math
import random
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import numpy as np

from blocks771 import render, observe

SEED = 7700121
POSITIONS = (919,1187,1276)
STOCK = {'aligned':(1187,1276), 'advance':(1187,), 'delay':(), 'echo':(1276,)}


def waveform(tx, folder, data, positions):
    changed = bytearray(data)
    for i in positions:
        changed[i//8] ^= 1 << (i%8)
    return render(tx, folder, changed)


def costs(waves, signals):
    # One matrix and one evaluation mask for every explanation of an input.
    windows = np.lib.stride_tricks.sliding_window_view(waves,49,axis=1)
    same = np.all(waves == waves[0], axis=0)
    train = np.lib.stride_tricks.sliding_window_view(same,49).all(axis=1)
    target = signals[:,24:-24].T
    fit, _, rank, _ = np.linalg.lstsq(windows[0,train],target[train],rcond=None)
    if rank != 49 or train.all() or not np.isfinite(fit).all():
        raise ValueError('training')
    print('train', int(train.sum()), 'score', int((~train).sum()), 'rank', rank)
    return np.array([np.sum((target[~train]-v[~train]@fit)**2,axis=0) for v in windows])


def checked_signal(tx, wave, arm, seed):
    # Match the pinned scalar channel bit for bit before interpreting NumPy costs.
    path = tx.parent/'filters.py'
    if sha256(path.read_bytes()).hexdigest() != 'ea894a3486ac164b5447e7176cd2c17840ccdeac957b2950f6ca092aa698137a':
        raise ValueError('filters')
    ns = {}
    exec(compile(path.read_bytes(), str(path), 'exec'), ns)
    def clamp(v):
        return max(-32767,min(32767,round(v)))
    x = list(map(int, wave))
    if arm in ('advance','delay'):
        padded = [0]*32 + x + [0]*32
        x = [clamp(math.fsum(w*padded[i+64-j] for j,w in enumerate(ns[arm]))) for i in range(len(x))]
    elif arm == 'echo':
        x = [clamp(v+.25*x[i-20]) if i>=20 else v for i,v in enumerate(x)]
    broad, fine = random.Random(seed+9000000), random.Random(seed+37000000)
    values = [clamp(clamp(v+broad.gauss(0,900))+4*fine.gauss(0,1)) for v in x]
    pcm = observe(wave,arm,seed)
    if not np.array_equal(values,pcm):
        raise ValueError('channel mismatch')
    return pcm


def run(tx):
    data = Random(SEED).randbytes(240)
    subsets = [tuple(j for j,on in zip(POSITIONS, flags) if on)
               for flags in product((0,1), repeat=3)]
    with TemporaryDirectory() as tmp:
        waves = np.stack([waveform(tx,Path(tmp),data,s) for s in subsets])
    obs = np.stack([checked_signal(tx,waves[0],arm,SEED) for arm in STOCK])
    values = costs(waves,obs)
    for arm,v in zip(STOCK,values.T,strict=True):
        order = np.argsort(v)
        print(arm, 'best', subsets[order[0]], 'runner', subsets[order[1]],
              'gap', round(v[order[1]]-v[order[0]],3),
              'stock minus true', round(v[subsets.index(STOCK[arm])]-v[0],3),
              'min rival minus true', round(min(v[1:])-v[0],3))


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
