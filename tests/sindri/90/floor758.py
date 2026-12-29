"""Held-out C12800US dip-depth challenge. Summarize only, never release bytes."""
import inspect
from pathlib import Path
import sys

import common756
import mean748
import mixture743 as mix
import noise737
import replay738
from shift656 import replace_once

SEEDS = [7580101,7580102,7580103,7580104]
LABELS = ('full','low','00','01','03','06','30')


def errors(payload, reference):
    return {8*j+k for j,(b,v) in enumerate(zip(payload,reference,strict=True))
            for k in range(8) if (b^v)&(1<<k)}


def select_payload(xobs,new,banks):
    options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
    outputs = list(dict.fromkeys(p for p,_ in options))
    rendered = []
    for p in outputs:
        rate,waveform = transmit(p,False)
        assert rate==48000 and len(waveform)==len(xobs)
        rendered.append(waveform)
    waves = np.array(rendered,dtype=float)
    obs = np.asarray(xobs,dtype=float)
    fit = calibrate(obs,new,waves)
    _,idx = compare(obs,new,waves,fit)
    return options, None if idx is None else outputs[idx]


TRIAL = """
        if rms!=4:
            continue
        raw,rc = decode(xobs)
        if new is None:
            options,winner = [(raw,rc)],raw
        else:
            options,winner = select_payload(xobs,new,banks)
        before = errors(raw,a.truth)
        after = errors(winner,a.truth) if winner is not None else set()
        flags = [f for v,f in options if v==winner]
        print('floor',a.seed,label,int(new is not None),len(before),rc,
              len(set(p for p,f in options)),int(any(p==a.truth for p,f in options)),
              len(after) if flags else -1,len(after-before),sum(flags),len(flags),
              new if new is not None else 'none',flush=True)
"""


def run(repo, job, timing, fixed):
    base = noise737.old.base
    original, generate = noise737.run, base.run
    mix.FRESH = [('clean' if s%2 else 'noise',s) for s in SEEDS]

    def subset(repo,job):
        base.CASES = [r for r in base.CASES if r[1] in SEEDS]
        assert [s for _,s in base.CASES]==SEEDS
        generate(repo,job)

    def score(repo,job):
        helper = replace_once(replay738.HELPER,'return errors, int(event',
                              'return payload, int(event')
        funcs = (mean748.conditional,common756.calibrate,common756.compare,errors,select_payload)
        source = replace_once(noise737.old.DRIVER,
            "for label in ['full','low','short','30','early','center','late']:",
            'for label in '+repr(LABELS)+':')
        source = replace_once(source,"floor = .30 if label=='30' else 0","floor = int(label)/100")
        noise737.old.DRIVER = helper+''.join(inspect.getsource(f) for f in funcs)+source
        noise737.TRIAL += TRIAL
        original(repo,job)

    base.run = subset
    noise737.run = score
    mix.run(repo,job,timing,fixed)


def check(log):
    pending = {(s,a) for s in SEEDS for a in LABELS}
    groups = {a:[] for a in LABELS}
    for line in log.read_text().splitlines():
        if not line.startswith('floor '):
            continue
        _,s,arm,*v = line.split()
        pending.remove((int(s),arm))
        flag,old,sc,n,hit,new,added,clean,total = map(int,v[:-1])
        assert {flag,sc,hit}<={0,1} and 0<=clean<=total<=1+2*flag
        assert 1<=n<=1+2*flag and (total==0)==(new==-1)
        assert flag==(v[-1]!='none') and (new!=0 or hit) and 0<=added<=max(0,new)
        if not flag:
            assert (old,sc,1,0)==(new,clean,total,added)
        groups[arm].append([flag,old==0,old>0 and sc,hit,new==0,old>0 and new==0,
                            old==0 and new!=0,new<0,new>0 and clean>0,
                            new==0 and clean==total,old,max(0,new),added])
    assert not pending
    for key,data in groups.items():
        print(key,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
