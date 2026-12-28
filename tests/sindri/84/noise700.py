"""Isolate noise bias on saved 150L joins. Filtering affects only the offline score."""
import sys
from pathlib import Path

import numpy as np
from direction699 import contrast, FIR, require, START


def run(roots):
    keys = set()
    for root,count in zip(roots,(12,18,12,16,16,16,28,16,12),strict=True):
        paths = sorted(root.glob('*/*/audio.wav'))
        require(len(paths)==count,'coverage')
        for path in paths:
            d = path.parent
            seed,arm = d.parent.name,d.name
            require((seed,arm) not in keys,'duplicate')
            keys.add((seed,arm))
            lines = (d/'observe.log').read_text().splitlines()
            vote, = [x.split()[3] for x in lines if x.startswith('SIGN646 stream ')]
            native = (d/'plain.stream.bin').read_bytes()
            truth = (d/'truth').read_bytes()
            require(native==(d/'observe.cat').read_bytes() and
                    any(' stream_ok=1 ' in x for x in lines),'native')
            x = np.frombuffer(path.read_bytes()[44:],dtype='<i2').astype(float)
            if seed.startswith(('681','68201')) and arm[-1] in '36':
                clean = (d.with_name(arm[:-1]+'0')/'audio.wav').read_bytes()
                require(np.array_equal(x[:START],np.frombuffer(clean[44:],dtype='<i2')[:START]),'lead')
            # Identical filter, unchanged windows and cutoffs on all traces.
            y = np.convolve(x[:500000],FIR,mode='same')
            results = []
            for signal in (x,y):
                r,q = contrast(signal)
                results.extend((round(r,6),round(q,6),int(vote=='4/0' and r>=.3711275 and q<.70)))
            print(seed,arm,vote,int(native==truth),*results,flush=True)


if __name__=='__main__':
    run([Path(x) for x in sys.argv[1:]])
