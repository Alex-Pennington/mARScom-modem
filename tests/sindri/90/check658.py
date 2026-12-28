"""Regression checks for selected baseline defects and paired controls."""
from pathlib import Path
import sys

from replay658 import CASES
from survey654 import SIDES, parse, require


def check(lines):
    records = list(map(parse, lines))
    rows = {(r['task'],r['label']):r for r in records}
    require(len(rows) == len(records) == 16 and
            set(rows) == {(k,v) for k,arms in CASES.items() for v in arms}, 'coverage')
    require(len({r['stream']['pcm'] for r in records}) == 16, 'duplicate PCM')
    for r in records:
        if 'blocks' in r:
            require(r['equal'] and not r['fallback'] and
                    not any(r[s]['inverse'] for s in SIDES), 'serial identity')
    for i, side in enumerate(SIDES):
        def expect(task, label, ok, n, errors, marker, clean=None):
            r = rows[task,label]
            e, = r[side]['events']
            require((e['ok'],e['n'],e['overlap_bit_errors'],e['eom']) ==
                    (ok,n,errors,bool(marker)), (task,label,side))
            if clean is None:
                require(e['sequence'] == (marker == 1), 'explicit vs inferred')
            else:
                require(e['clean'] == clean, 'clean flag')
            return r
        a,b,c,d = CASES
        for task in (a,b,c):
            expect(task,'full',True,240,0,1)
        expect(a,'short',True,120,0,1)
        expect(a,'legacy',True,120,0,2)
        expect(a,'none-mid',False,0,0,0)
        late = expect(a,'none-late',bool(i),(240,180)[i],(21,0)[i],1-i)
        last, = late['blocks']
        require(last['last'] and last['passed'] and not last['before_finish']
                and not last['wrong'] and not last['eom'], 'late release')
        for task in (b,c):
            expect(task,'dip-full',True,240,0,1)
        expect(b,'ramp-full',False,240,0,1)
        for task, arm, ok, errors, k, extent in [
            (b,'step-full',False,(14,18),7,(78,90)),
            (c,'step-full',True,(13,15),3,(67,90)),
            (c,'ramp-full',True,(3,9),3,(67,90))]:
            r = expect(task,arm,ok,240,errors[i],1)
            require([j for j,v in enumerate(r['blocks'])
                     if v['before_finish'] and v['passed'] and v['wrong']] == [k],
                    'early wrong')
            block = r['blocks'][k]
            require((block['offset'],block['end']) == extent, 'release extent')
        expect(d,'full',True,240,0,1,True)
        expect(d,'dip-full',True,240,142,1,True)
        expect(d,'step-full',False,576,504,0,False)
    print('4 selected baseline IDs, 16 arms, both paths reproduced')


if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
