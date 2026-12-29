"""One update flag at a time. Preserve the rest of each native schedule."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from flags896 import build, instrument, run


def single(waves, native, replay):
    for j, (left, right) in enumerate(zip(native[0][1], native[1][1], strict=True)):
        if left == right:
            continue
        for i, pcm in enumerate(waves):
            stock, schedule = native[i]
            change = schedule[:j]+native[1-i][1][j]+schedule[j+1:]
            assert sum(a != b for a,b in zip(change, schedule, strict=True)) == 1
            obs, readback = replay(pcm, change)
            assert change == readback and stock[0] == obs[0]
            _, _, signed, clean, bad, test, flipped = obs
            print(j, i, schedule[j], change[j], signed, clean, bad, test, flipped, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument),
            intervention=single)
