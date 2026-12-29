"""Shift turn onset 100 ms earlier than 794, keeping the paired lengths."""
from pathlib import Path
import sys
import tempfile

import length783
import trace784
from order794 import check, instrument, variant


def capture(root,core,seed,n):
    assert n in (239,240)
    generate=variant(trace784.capture,'randbytes(240)',f'randbytes(240)[:{n}]')
    return generate(root,seed,core.signals,shift=182400)


def run(root,core):
    for seed in (7950201,7950202):
        for n in (239,240):
            for label,truth,pair,h,d in capture(root,core,seed,n):
                print(seed,n,label,*check(core,truth,pair,h,d),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        length783.build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root)
        instrument(root)
        sys.path.insert(0,tmp)
        import core
        run(root,core)
