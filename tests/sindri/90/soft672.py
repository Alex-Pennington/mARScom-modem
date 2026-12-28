"""Hold the soft minimum flag fixed on disjoint C12800US controls."""
from pathlib import Path
import sys
import soft671
from check671 import collect
from survey654 import require

CASES = [(('clean' if k<=2 else 'noise')+f'/C12800US/hold672-{k}',6720100+k)
         for k in range(1,5)]
LABELS = ('full','short','low','90','80','70')


def run(repo, job):
    previous = soft671.CASES, soft671.DRIVER
    try:
        soft671.CASES = CASES
        soft671.DRIVER = soft671.replace_once(previous[1],
            "('full','short','low','95','85','65','30','00')",repr(LABELS))
        soft671.run(repo,job)
    finally:
        soft671.CASES, soft671.DRIVER = previous


def check(lines):
    events = collect(lines,CASES,LABELS)
    valid = [e for e in events if e['clean'] and e['exact']]
    wrong = [e for e in events if e['clean'] and not e['exact']]
    require(valid and wrong,'missing contrast')
    require((len(valid),len(wrong),sum(e['minimum']<4 for e in valid),
             sum(e['minimum']>=4 for e in wrong))==(17,7,3,2),'frozen score')
    require(sum(e['errors'] for e in wrong)==168 and sum(e['saturated'] for e in wrong)==40,
            'wrong counts')
    # Retrospective joint counterexample, same 240-byte length.
    a,b = events[11],events[18]
    require(a['errors']==24 and b['exact'] and a['n']==b['n']==240 and
            a['minimum']>=b['minimum'] and a['energy']>=b['energy'] and
            a['weak']<=b['weak'] and all(x>=y for x,y in zip(a['snr'],b['snr'],strict=True)),
            'joint ordering')
    print('clean exact, false alarms, clean wrong, misses, other',
          len(valid),sum(e['minimum']<4 for e in valid),
          len(wrong),sum(e['minimum']>=4 for e in wrong),len(events)-len(valid)-len(wrong))
    print('lowest exact, highest wrong',min(e['minimum'] for e in valid),
          max(e['minimum'] for e in wrong))
    print('wrong bits, saturated',sum(e['errors'] for e in wrong),sum(e['saturated'] for e in wrong))


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--check':
        check(Path(sys.argv[2]).read_text().splitlines())
    else:
        run(*(Path(x).resolve() for x in sys.argv[1:]))
