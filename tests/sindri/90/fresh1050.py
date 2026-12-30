# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen two-seed test of conditional 150S Playback list coverage."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from feedback1023 import trace
from float1019 import build
from fresh1003 import iq_bytes, receive, render
from locate1032 import metrics
from quarter957 import packed, observe, shifts
from full1047 import full, contest, three, errors


def capture(root,d,exe,dest,key,pcm,truth):
    import modem
    iq = iq_bytes(modem,d,pcm)
    stock,f,payload,_ = receive(root/'rx',d,iq)
    traced,_,other,log = receive(exe,d,iq)
    assert stock==traced and payload==other
    assert f['success']==f['eom']=='1' and len(payload)==240
    lines = [l for l in log.splitlines() if l.startswith(
        ('F1023 ','Q1019 ','SYM1020 ','MAP1019 '))]
    raw = np.array([float.fromhex(l.split()[1]) for l in lines if l.startswith('Q1019 ')])
    mapping, = [[int(x) for x in l.split()[1:]] for l in lines if l.startswith('MAP1019 ')]
    assert sorted(mapping)==list(range(720)) and 18000<len(raw)<=18720
    q = np.pad(np.clip(raw,-127,127).astype(np.int8),(0,18720-len(raw)))
    repeats = q.reshape(-1,720)[:,mapping].copy()
    rows = repeats.reshape(-1,4,2).transpose(0,2,1).reshape(-1,4)
    v = rows.sum(axis=1).clip(-127,127).astype(np.int8)
    assert packed(observe(v.tolist(),1920)[0])==payload
    (dest/key).write_text('\n'.join(lines))
    (dest/(key+'.cache')).write_bytes(truth+v.tobytes()+repeats.tobytes())
    (dest/(key+'.pin')).write_bytes(sha256(pcm).digest()+payload)


def compare(root,d,traces,half,pcm,truth):
    rolling = [packed(observe(t,1920)[0]) for t in traces]
    options = [three(t[:3840]) for t in traces]
    ties = [t for _,t in options]
    words = list(dict.fromkeys(rolling+[w for group,_ in options for w in group]))
    old = len(words)
    extra = packed(observe(half,1920)[0])
    if extra not in words:
        words.append(extra)
    waves = [full(render(root,d,w,())) for w in words]
    before,after = [[contest(full(y),waves[:n])[0] for y in pcm] for n in (old,len(words))]
    err = lambda w: len(errors(truth,w))
    print('rolling',list(map(err,rolling)),'ties',ties,'options',list(map(err,words)),
          'old size',old,'extra index',words.index(extra),'raw winners',before,after)
    def result(indices):
        return [None if i is None or any(ties) else words[i] for i in indices]
    a,b = result(before),result(after)
    gain = sum(x!=truth and y==truth for x,y in zip(a,b))
    loss = sum(x==truth and y!=truth for x,y in zip(a,b))
    wrong = sum(y is not None and y!=truth and x!=y for x,y in zip(a,b))
    print('truth missing before/after',truth not in words[:old],truth not in words,
          'unresolved',a.count(None),b.count(None),'exact',a.count(truth),b.count(truth),
          'gains losses changed-wrong',gain,loss,wrong,flush=True)
    return b.count(truth),gain


def run(root,d,dest,replay):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    if not replay:
        dest.mkdir(mode=0o700)
        exe = build(root,d,trace)
    exact = gains = 0
    for seed in (10500101,10500102):
        args = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        raw = dict(core.signals(render(root,d,args.truth,()),args))['noise']
        pcm = [raw]
        for _,signal,clips in shifts(raw,(.25,-.25)):
            assert not clips
            pcm.append(signal)
        assert len(pcm)==3
        print(seed,[core.sha(y)[:16] for y in pcm],flush=True)
        traces = []
        for i,y in enumerate(pcm):
            key = f'{seed}-{i}'
            if not replay:
                capture(root,d,exe,dest,key,y,args.truth)
            stock,half = metrics(dest,dest,key,'.cache')
            v = stock.tolist()
            assert (dest/(key+'.pin')).read_bytes()==sha256(y).digest()+packed(observe(v,1920)[0])
            traces.append(v)
            if i==0:
                native = half.tolist()
        n,g = compare(root,d,traces,native,pcm,args.truth)
        exact += n
        gains += g
    print('exact',exact,'gains',gains,'pass' if exact==6 and gains else 'reject')


if __name__=='__main__':
    if not __debug__ or sys.argv[3:] not in ([],['replay']):
        raise RuntimeError('enable assertions and supply root, private directory and optional replay')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),Path(sys.argv[2]).resolve(),bool(sys.argv[3:]))
