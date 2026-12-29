"""300S window edge at +4320 ms. Monitor full framing and prefix separately."""
from pathlib import Path
import sys
import tempfile

import length783
from width787 import capture, instrument, measure


def run(root,core):
    for seed in (7880201,7880202):
        for label,truth,pair,h,d in capture(root,seed,core.signals,shift=207360):
            print(seed,label,len(pair[0]),h['whole_eom'],h['stream_eom'],
                  *measure(core,truth,pair,h,d),flush=True)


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
