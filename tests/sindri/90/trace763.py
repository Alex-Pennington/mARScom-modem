"""Trace intact and corrected error positions with a native first-block observer."""
from pathlib import Path
import sys

import native762
from shift656 import replace_once

TRACE = """
fs = 48000
watch = None
for arm in arms761:
    target = a.truth[:120] if arm=='short' else a.truth
    with np.load(Path(cache)/f'{a.seed}-{arm}.npz',allow_pickle=False) as f:
        observed = array.array('h',f['observed'].tolist())
    def examine(label,pcm):
        global soft,watch
        soft = {}
        bad,clean = decode(pcm)
        assert clean and soft['whole']==soft['stream']
        llr = soft['whole'][:1536]
        def margin(i):
            return llr[i]*(-1 if (target[i//8]>>(i%8))&1 else 1)
        for i in range(min(len(target)*8,1536)):
            assert (llr[i]<0)==bool(((target[i//8]>>(i%8))&1)^(i in bad))
        if arm=='full':
            if a.seed==7610104:
                watch, = bad
            else:
                assert not bad
                watch = min(range(1536),key=lambda j: abs(llr[j]))
        usable = watch<min(len(target)*8,1536)
        print('trace',a.seed,arm,label,len(bad),watch,watch in bad,
              margin(watch) if usable else None,
              sum(abs(v)<abs(llr[watch]) for v in llr) if usable else None,
              ','.join(map(str,sorted(bad))) or '-',flush=True)
        return bad
    old,sc,new,nc,added,removed = baseline[a.seed,arm]
    pred = pins[a.seed,arm]
    if pred is None:
        intact = examine('intact',observed)
        assert old==new==len(intact) and sc==nc==1 and not (added or removed)
    else:
        loc,minimum = pred
        fit = examine('estimated',invert(observed,loc,minimum) if minimum else fitted(observed,loc))
        assert len(fit)==new and nc==1
        if arm!='000':
            known = examine('known',invert(observed,19516,int(arm)/1000))
            if new:
                assert len(known)==supplied[a.seed,arm]
"""


def run(repo,job,cache,log):
    native762.check(log)
    records, known = {}, {}
    for line in log.read_text().splitlines():
        kind,s,arm,*v = line.split()
        if kind=='pair':
            records[int(s),arm] = list(map(int,v))
        elif v[0]=='both':
            known[int(s),arm] = int(v[1])
    base = native762.base
    execute,compare = base.run,base.COMPARE

    def trace(repo,job):
        base.CASES = [r for r in base.CASES if r[1] in (7610103,7610104)]
        base.COMPARE = compare
        base.DRIVER = replace_once(base.DRIVER,native762.DRIVER,
            'baseline='+repr(records)+'\nsupplied='+repr(known)+'\n'+TRACE)
        compile(base.DRIVER,'trace763','exec')
        execute(repo,job)

    base.run = trace
    native762.run(repo,job,cache)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
