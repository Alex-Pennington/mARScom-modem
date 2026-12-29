"""Test joint versus complementary adaptation choices on the 896 waveforms."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from flags896 import build, instrument, run


def paired(waves, native, replay):
    groups = ((186,196), (152,158,166))
    diff = {j for j,(u,v) in enumerate(zip(native[0][1], native[1][1], strict=True)) if u!=v}
    assert diff in (set().union(*groups), {190,195})
    for i, pcm in enumerate(waves):
        stock, flags = native[i]
        for group in groups:
            # The control's schedules agree here. Toggle the same indices as a stress control.
            change = ''.join(str(1-int(f)) if j in group else f for j,f in enumerate(flags))
            if 196 in diff:
                assert all(change[j] == native[1-i][1][j] for j in group)
            obs, readback = replay(pcm, change)
            assert change == readback and stock[0] == obs[0]
            print(i, group, 'before', [flags[j] for j in group], 'after', obs[2:], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument),
            intervention=paired)
