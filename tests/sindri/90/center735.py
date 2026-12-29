"""Isolate the lost center sample on pinned 732 PCM. Uses known attenuation."""
from pathlib import Path
import sys

import inverse734 as prev
from shift656 import replace_once


def run(repo, job, path):
    s = replace_once(prev.DRIVER,
                     "for label, floor, cap, shift in [('00',0,10,0), ('00',0,50,0), ('00',0,50,20), ('30',.30,50,0)]:",
                     """label, floor, cap = '00', 0, 1000
assert envelope(1199, 0) > 1/cap and envelope(1201, 0) > 1/cap
for fill, shift in [(False,0), (True,0), (True,-1), (True,1)]:""")
    s = replace_once(s, "    assert sha(y.tobytes()) not in seen", """    center = turn+shift+1200
    if fill:
        y[center] = clamp((y[center-1]+y[center+1])/2)
    else:
        assert y[center] == 0
    assert sha(y.tobytes()) not in seen""")
    prev.DRIVER = replace_once(s, 'print(a.seed, label, cap, shift, events',
                               'print(a.seed, label, fill, shift, events')
    prev.run(repo, job, path)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(v).resolve() for v in sys.argv[1:]))
