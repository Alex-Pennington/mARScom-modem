"""Score single-coordinate erasures without choosing an output."""
from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from agree922 import load
from metric916 import build, replay
from support929 import observe


def run(exe,fresh,short):
    for path in (fresh/'9240101-noise',short/'noise'):
        truth,v = load(path)
        emitted,_,mask = observe(v,1920)
        bad = {i for i,b in enumerate(emitted) if b!=truth[i]}
        assert bad == ({653,656} if path.parent==fresh else {659,661})
        # Only positions 30, 33, 48 overlap the 928 individual tests.
        known = {30:{653,656},33:set(),48:{653,656}} if path.parent==fresh else {}
        assert known.keys() <= {i-1260 for i in mask}
        todo = [j for j in mask if j-1260 not in known]
        rows = []
        for j in todo:
            altered = list(v)
            altered[j] = 0
            rows.append(altered + [0]*(4680-len(v)))
        # Decoder releases every payload bit by step 1953. End padding is later.
        assert len(v)>=2*(1920+34)
        for j,msb in zip(todo,replay(exe,truth,rows),strict=True):
            known[j-1260] = {i^7 for i in msb}
        counts = Counter()
        for j,errors in sorted(known.items()):
            label = ('exact' if not errors else 'added' if errors-bad else
                     'unchanged' if errors==bad else 'partial')
            counts[label] += 1
            print(j,label,sorted(errors),sorted(errors-bad))
        print(path.name,len(todo),counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(),Path(tmp)),Path(sys.argv[2]),Path(sys.argv[3]))
