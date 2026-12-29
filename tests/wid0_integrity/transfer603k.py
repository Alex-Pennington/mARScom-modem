# SPDX-License-Identifier: GPL-3.0-or-later
"""Four selected #101 probes, native trace plus unmodified 603h, no fleet work."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from adjacent603h import ROOT, build, insert, observe, ramp
from residual603i import capture, examine, instrument


def run(out, pair):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for seed,arm,expect in [(29120211,0,'EE'),(29120211,1,'WW'),
                                (29120211,-1,'WW'),(29120206,-1,'WE')]:
            bits,base,noise,start = ramp.fixture(out,work,seed)
            x = ramp.fourier(base,ramp.delay(len(base),start,arm))[0] if arm else base
            z = capture(out,work,x+noise,allow_call=True)
            z['bits'] = bits
            wave = work/'wave'
            stock,trial = [observe(pair,w,wave,bits) for w in (24,'adj')]
            assert stock[0]+trial[0]==expect
            assert stock[-1][:5]==trial[-1][:5]==[1,1,1,240,7]
            assert np.array_equal(z['delivered'],np.unpackbits(np.frombuffer(
                                  bytes.fromhex(stock[-1][-1]),np.uint8)))
            assert expect=='WE' or stock[-1]==trial[-1]
            print(seed,arm,expect,'pair',stock[1],trial[1],flush=True)
            examine(z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        out = Path(d)
        ramp.build(ROOT,out)
        instrument(out)
        pair = out/'pair'
        pair.mkdir()
        build(pair,'adj',insert)
        run(out,pair)
