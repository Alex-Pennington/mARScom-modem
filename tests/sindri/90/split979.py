"""Independent transfer test for neither-optimal adjacent rolling decisions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from context973 import delta
from scan977 import audit, bit, build, horizons, read, verify


def select(v, early):
    indices = []
    for j, (a,b) in enumerate(horizons(v)):
        if a.bit_count() != 1 or b.bit_count() != 1:
            continue
        chosen = bit(*early[j:j+2])
        if chosen & (a | b):
            continue
        audit(v,j,(a,b))
        assert a == bit(early[j], 1-early[j+1])
        assert b == bit(1-early[j], early[j+1])
        indices.append(j)
    return indices


def cases(pairs, clock, factors, held):
    for s in (9340101,9340102):
        for k in ('intact','noise'):
            yield pairs, f'{s}-{k}'
    for k in ('delay','clock'):
        yield factors, f'9240101-{k}'
    yield clock, '9240101-noise'
    for s in (9680101,9680102):
        for k in range(3):
            yield held, f'{s}-{k}'


def run(exe, *dirs):
    for folder, key in cases(*dirs):
        truth, v = read(folder, key)
        (early, _), = verify(exe, truth, [v], False)
        indices = select(v, early)
        original = set(delta(early, truth))
        scores = []
        for offset in (1,0):
            changes = {j+offset for j in indices}
            scores.append((len(original ^ changes), len(original & changes), len(changes-original)))
        print(key,len(original),indices,*scores)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path,sys.argv[2:]))
