# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the nine positive witnesses with C++ and a best-other-path recurrence."""
from pathlib import Path
from tempfile import TemporaryDirectory
from agreement604gq import build,closed,gp,report,np
from third604gl import check
from train516 import rake


def other(bits,coded):
    """Best cyclic path differing in at least one input bit, in encoder order."""
    if len(bits)<6 or coded.shape!=(len(bits),2) or not np.isfinite(coded).all():
        raise ValueError('invalid scores or length')
    if not np.isin(bits,[0,1]).all():
        raise ValueError('not a bit string')
    # State is the last six bits with the newest in the low position.
    start=int(''.join(str(int(x)) for x in bits[-6:]),2)
    alt=np.full((64,64),-np.inf)
    np.fill_diagonal(alt,0.)
    alt[start,start]=-np.inf
    prefix=0.
    state=start
    sign=np.array([[1-2*((reg&taps).bit_count()%2) for taps in (0o155,0o117)]
                   for reg in range(128)])
    for b,pair in zip(bits,coded):
        score=sign@pair
        # Every already divergent prefix can use either bit. Registers
        # differing in the high bit have the same successor.
        choices=np.repeat(alt,2,axis=1)+score
        alt=np.maximum(choices[:,:64],choices[:,64:])
        same=2*state+int(b)
        flip=same^1
        alt[start,flip%64]=max(alt[start,flip%64],prefix+score[flip])
        prefix+=score[same]
        state=same%64
    assert state==start
    return float(prefix),float(np.diag(alt).max())


def verify(record,exe):
    target,_,_,corr,used,raw=record
    bits=np.roll(np.unpackbits(np.frombuffer(bytes.fromhex(target),dtype=np.uint8)),-6)
    masks=gp.additions(used)
    for name,z in [('native',corr),('flat',raw)]:
        data=np.stack([rake(z,mask,gp.h.labels(target)).reshape(40,2) for mask in masks])
        assert (closed(exe,data)==target).all()
        margins=[]
        for soft in data:
            truth,rival=other(bits,soft.ravel()[np.arange(80)*11%80].reshape(40,2))
            assert abs(truth-check(target,soft))<1e-8
            assert truth-rival>1e-8
            margins.append(truth-rival)
        print(name,'truth over best other',np.round(margins,6).tolist())


def evaluate(seed,record):
    if seed==4801966:
        with TemporaryDirectory() as tmp:
            exe=Path(tmp)/'closed'
            build(exe)
            verify(record,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
