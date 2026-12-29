"""Apply the unmodified 967 list rule to the four 1003 observations."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from context1006 import PINS, SimpleNamespace, observe, packed, records, render, sha256
from three967 import errors, select


def run(root,d,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    for key,truth,v,_ in records(fresh):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),truth=packed(truth),sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))[kind]
        assert core.sha(raw)[:16] == PINS[key]
        early,_,_ = observe(v.tolist(),1920)
        words,rank,gap,err = select(root,d,raw,0,v[:3840].tolist())
        bad = [len(errors(args.truth,w)) for w in words]
        print(key,len(errors(args.truth,packed(early))),bad,rank,round(gap),err,
              flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
