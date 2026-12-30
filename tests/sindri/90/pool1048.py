# SPDX-License-Identifier: GPL-3.0-or-later
"""Complete the 1003 noise timing lists with four missing captures, then score."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from count941 import histogram, best, metric, check
from quarter957 import build, iq_bytes, receive, sha256, shifts
from full1047 import (full, records, PINS, SimpleNamespace, errors, packed, observe,
                      contest, three, render)


def get(root,d,exe,raw,cache,truth,capture):
    import modem
    if capture:
        iq = iq_bytes(modem,d,raw)
        stock,f,payload,_ = receive(root/'rx',d,iq)
        traced,_,other,log = receive(exe,d,iq)
        assert stock==traced and other==payload
        assert f['success']==f['eom']=='1' and len(payload)==240
        line, = [s.split() for s in log.splitlines() if s.startswith('S920 ')]
        v = list(map(int,line[1:]))
        assert len(v)==4680 and packed(observe(v,1920)[0])==payload
        with cache.open('xb') as stream:
            stream.write(sha256(raw).digest()+truth+payload+bytes(x&255 for x in v))
    data = cache.read_bytes()
    assert len(data)==5192 and data[:272]==sha256(raw).digest()+truth
    v = [x-256 if x>=128 else x for x in data[512:]]
    assert packed(observe(v,1920)[0])==data[272:512]
    return v


def run(root,d,fresh,cache,capture):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    check()
    exe = build(root,d) if capture else None
    for key,bits,v,_ in records(fresh):
        if not key.endswith('-noise'):
            continue
        seed = int(key.split('-')[0])
        args = SimpleNamespace(seed=seed,truth=packed(bits),sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))['noise']
        assert core.sha(raw)[:16]==PINS[key]
        pcm = [raw]
        traces = [v.tolist()]
        for i,(_,signal,clips) in enumerate(shifts(raw,(.25,-.25)),1):
            assert not clips
            pcm.append(signal)
            traces.append(get(root,d,exe,signal,cache/f'{seed}-{i}',args.truth,capture))
        base = [packed(observe(t,1920)[0]) for t in traces]
        options = [three(t[:3840]) for t in traces]
        words = list(dict.fromkeys(base+[w for group,_ in options for w in group]))
        waves = [full(render(root,d,w,())) for w in words]
        winners = [contest(full(y),waves)[0] for y in pcm]
        print(seed,'PCM',[core.sha(y)[:16] for y in pcm],flush=True)
        print(seed,'stock',[len(errors(args.truth,w)) for w in base],
              'list',[len(errors(args.truth,w)) for w in words],
              'ties',[flag for _,flag in options],'indices before tie check',winners,flush=True)

        for index,trace in enumerate(traces[1:],1):
            metrics = trace[:3840]
            ref = metric(bits,metrics)
            counts = histogram(metrics,ref)
            first = best(metrics)
            low = [k for k in sorted(counts)[:8] for _ in range(min(8,counts[k]))][:8]
            assert low==[k for k in first if k<=ref]
            print(seed,index,'ranks',counts.total()-counts[ref]+1,counts.total(),
                  'excess',ref-min(counts),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[4:] not in ([],['capture']):
        raise RuntimeError('enable assertions and use optional capture only on new traces')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),Path(sys.argv[2]),Path(sys.argv[3]),
            sys.argv[4:]==['capture'])
