"""Factor a known false flip into surrounding bit context and received waveform."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from floor758 import errors
from joint878 import costs
from noise774 import local, fade
from taps767 import score


def flip(data, bit):
    out = bytearray(data)
    out[bit//8] ^= 1 << (bit%8)
    return bytes(out)


def measure(a, ns, seed, bit, expected, floor):
    a.seed = seed
    a.truth = Random(seed).randbytes(240)
    x = ns['render'](a.truth)
    clear = ns['channel'](x,'aligned')
    # 772 fades the noisy recording, 774 fades before adding noise.
    dip = fade(clear,0.) if floor is None else ns['channel'](fade(x,floor),'aligned')
    intact, _, ok, _ = ns['observe'](clear,1920)
    assert ok and intact == a.truth
    raw,soft,clean,variant = ns['observe'](dip,1920)
    old = errors(raw,a.truth)
    assert clean and bit not in old and len(old)==expected
    result = ns['compare'](dip,raw,soft,clean,variant)
    assert result['test']==bit and result['selected']!=result['whole']
    qr = sum(u-v for u,v,_,_ in result['segments'])
    waves = np.array([ns['render'](v) for data in (raw,a.truth)
                      for v in (data,flip(data,bit))],dtype=float)
    obs = np.array([dip,clear],dtype=float)
    pair = np.array([[score(y,waves[k:k+2]) for y in obs] for k in (0,2)])
    assert np.isclose(pair[0,0],qr,atol=.01,rtol=1e-8)
    common = costs(waves,obs)
    joint = common[::2]-common[1::2]
    print(seed,bit,expected,'pair',np.round(pair,2).tolist(),'joint',np.round(joint,2).tolist())
    return pair,joint


def run(bundle):
    with local(bundle) as (a,ns):
        measure(a,ns,7720102,455,142,None)
        measure(a,ns,7740103,581,71,.50)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
