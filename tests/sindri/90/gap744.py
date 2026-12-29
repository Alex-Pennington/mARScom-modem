"""Does a single threshold separate complementary timing recoveries?"""
import math
from pathlib import Path
import sys

import mixture743 as mix
import noise737

FRESH = [('clean' if k % 2 else 'noise', 7440100+k) for k in range(1, 5)]
CUT = 2*math.log(99)


def fresh(repo, job, timing, fixed):
    # Reuse the frozen generator, but build and emit only the new cases.
    base = noise737.old.base
    original = base.run

    def subset(repo, job):
        base.CASES = [p for p in base.CASES if p[1] in {s for _,s in FRESH}]
        assert [s for _,s in base.CASES] == [s for _,s in FRESH]
        original(repo, job)

    base.run = subset
    mix.FRESH = FRESH
    mix.run(repo, job, timing, fixed)


def summarize(name, data):
    # Partition the fades into both exact, only 737, only 743 and neither.
    counts = [sum((a==c,b==c)==x for _,_,_,c,a,b,_ in data)
              for x in ((True,True),(True,False),(False,True),(False,False))]
    assert sum(counts)==len(data)
    print(name,'both/old/new/neither',*counts)

    def measure(t):
        use = [r for r in data if r[6]>=t]
        gain = sum(a!=c and b==c for _,_,_,c,a,b,_ in use)
        loss = sum(a==c and b!=c for _,_,_,c,a,b,_ in use)
        return counts[0]+counts[1]+gain-loss, gain, loss, len(use)

    cuts = {math.inf,0.0,*(row[6] for row in data)}
    options = [measure(t) for t in cuts]
    print(name,'oracle',sum(counts[:3]),'best exact',max(x[0] for x in options),
          'most gains without losses',max(x[1] for x in options if x[2]==0),
          'frozen exact/gain/loss/uses',*measure(CUT))
    for row in data:
        if row[3:6].count(row[3])<3:
            print('dispute',*row)


def check(timing, saved, new):
    mix.check(timing, saved)

    def rows(log):
        return [r.split()[1:] for r in log.read_text().splitlines() if r.startswith('fit ')]

    prior = rows(saved)
    trial = rows(new)
    targets = dict(early=19116,center=19516,late=19916)
    expected = [[str(s),arm,str(q),str(targets.get(arm))]
                for _,s in FRESH for arm in mix.prior.ARMS for q in (0,1,4)]
    assert len(prior)==254 and [r[:4] for r in trial]==expected
    assert not {r[0] for r in prior}.intersection(r[0] for r in trial)
    for label, table in [('prior',prior),('fresh',trial)]:
        fades = []
        for seed,arm,q,c,a,b,gap in table:
            if c=='None':
                assert a==b==gap=='None'
                continue
            assert math.isfinite(float(gap)) and float(gap)>=0 and abs(int(a)-int(b))<=6
            fades.append((seed,arm,q,int(c),int(a),int(b),float(gap)))
        assert len(fades)==(110 if label=='prior' else 36)
        summarize(label,fades)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        fresh(*(Path(s).resolve() for s in sys.argv[1:]))
