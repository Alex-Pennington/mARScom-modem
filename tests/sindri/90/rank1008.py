"""Rank all 32 terminal alternatives for 10030102 using only waveform residual."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from context1006 import (PINS, SimpleNamespace, cost, fit, flip, impair, masks, np,
                         observe, packed, records, render, sha256, wave)


def run(root,d,fresh,log):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    changes = sorted(masks(log)['10030102'])
    assert len(changes) == 5
    templates = {}
    for key,truth,v,_ in records(fresh):
        if not key.startswith('10030102-'):
            continue
        args = SimpleNamespace(seed=10030102, truth=packed(truth), sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))[key.split('-')[1]]
        assert core.sha(raw)[:16] == PINS[key]
        y = np.frombuffer(raw,dtype='<i2').astype(float)
        early, terminal, _ = observe(v.tolist(),1920)
        timing = fit(y,wave(root,d,early))
        scores = []
        for mask in range(32):
            word = terminal.copy()
            for j,indices in enumerate(changes):
                if mask >> j & 1:
                    word = flip(word,indices)
            tag = packed(word)
            if tag not in templates:
                templates[tag] = wave(root,d,word).astype(np.int16)
            x = impair(templates[tag].astype(float),*timing)
            scores.append((cost(y[32:-32],x[32:-32],len(y)),mask,tag))
        assert len(set(t for _,_,t in scores)) == 32
        scores.sort()
        margin = scores[1][0]-scores[0][0]
        rank, = [i for i,(_,_,t) in enumerate(scores,1) if t == args.truth]
        errors = sum((b^a).bit_count() for a,b in zip(args.truth,scores[0][2],strict=True))
        print(key,rank,scores[0][1],errors,round(margin),round(scores[rank-1][0]-scores[0][0]),
              flush=True)
    assert len(templates) == 32


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
