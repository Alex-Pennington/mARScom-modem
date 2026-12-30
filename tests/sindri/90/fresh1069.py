# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen, native 150S checks. No changes to delivery."""
from fresh1050 import (sha256,Path,Random,sys,TemporaryDirectory,SimpleNamespace,
                       build,trace,render,capture)
from symmetric1068 import check

PANEL = ((10690101,30000),(10690102,36000))


def screen(root,d,dest,replay,panel=PANEL):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    if not replay:
        dest.mkdir(mode=0o700)
        exe = build(root,d,trace)
    for seed,sigma in panel:
        a = SimpleNamespace(seed=seed,sigma=sigma,truth=Random(seed).randbytes(240))
        inputs = dict(core.signals(render(root,d,a.truth,()),a))
        for label in ('intact','noise'):
            key = f'{seed}-{label}'
            pcm = inputs[label]
            print(key,sha256(pcm).hexdigest()[:16],flush=True)
            if not replay:
                capture(root,d,exe,dest,key,pcm,a.truth)
            pin = (dest/(key+'.pin')).read_bytes()
            assert pin[:32]==sha256(pcm).digest() and len(pin)==272
            check(dest,dest,key,'.cache')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        screen(Path(sys.argv[1]).resolve(),Path(tmp),Path(sys.argv[2]),sys.argv[3:]==['replay'])
