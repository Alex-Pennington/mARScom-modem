"""Move the D12L turn into data. Reuse the pinned 656 instrumentation and channel."""
from pathlib import Path
import sys
import shift656
from survey654 import SIDES, parse, require

SEEDS = (6670201, 6670202)
SHIFTS = (0, 640)


def run(repo, job):
    old = shift656.DRIVER, shift656.SEEDS
    try:
        shift656.DRIVER = shift656.replace_once(old[0], '(-1280,0,1280)', str(SHIFTS))
        shift656.SEEDS = SEEDS
        shift656.run(repo, job)
    finally:
        shift656.DRIVER, shift656.SEEDS = old


def check(lines):
    rows = {}
    for line in lines:
        r = parse(line)
        key = r['seed'], r['side'], r['label'], r['shift']
        require(key not in rows, 'duplicate')
        e, = r['events']
        require(e['ok'] and e['sync'] and e['eom'] and e['detected']=='12'
                and e['checksum'] and e['il']=='long' and e['eq']==e['blocks']==1
                and e['bit']==8*e['n']==r['expected'] and len(e['tau'])==65
                and e['boundaries']==[62], 'unexpected verdict or framing')
        if r['label']!='ramp-full':
            require(e['exact'] and not e['errors'] and not e['span'], 'control loss')
        if r['shift'] is not None:
            t = r['turn']
            require(t == 31766+r['shift'], 'turn')
            # Probe zero is the last preamble mini-probe. 24 of 384 symbols.
            p = e['start']/6 + 20*1280
            require((t<p and t+400>p+80) if r['shift']==0 else
                    (t>p+80 and t+400<p+1280), 'probe overlap')
        rows[key] = e
    require(len(rows)==24, 'coverage')
    for seed in SEEDS:
        def pair(label, shift=None):
            a,b = (rows[seed,side,label,shift] for side in SIDES)
            require(a==b, 'path divergence')
            return a
        require(pair('full')['bit']==1920 and pair('short')['bit']==960, 'length')
        for shift in SHIFTS:
            a,b = pair('ramp-full',shift), pair('dip-full',shift)
            require(a['bit']==b['bit']==1920 and a['start']==b['start'], 'alignment')
            changes = [(i,round(x-y,7)) for i,(x,y) in enumerate(zip(a['tau'],b['tau'])) if x!=y]
            print(seed, shift, a['errors'], a['span'], a['agree'], b['agree'],
                  a['start'], changes[:1], a['tau'][20]-b['tau'][20])


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--check':
        check(Path(sys.argv[2]).read_text().splitlines())
    else:
        run(*(Path(x).resolve() for x in sys.argv[1:]))
