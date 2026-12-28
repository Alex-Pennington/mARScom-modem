"""Reproduction assertions for 659 on the pinned baseline, not a receiver gate."""
import json
from pathlib import Path
import sys

from extent659 import CASES, LABELS, SIDES, require


def check(lines):
    rows = [json.loads(line) for line in lines]
    cases = {(r['task'],r['label']):r for r in rows}
    require(len(rows) == len(cases) == 16, 'inventory')
    for (task,seed,size), errors in zip(CASES,[(21,None),(None,None),(1,6),(4,11)],strict=True):
        for arm in LABELS:
            r = cases[task,arm]
            require(r['seed']==seed and r['equal'] and not r['fallback'], 'identity')
            for side, bad in zip(SIDES,errors,strict=True):
                rec = r[side]
                j, e = rec['judge'], rec['result']
                require((j['multipath'],j['later'],j['countdown'],j['mmse'],j['bf']) ==
                        (0,0,-1,0,288), 'acquisition or equalizer')
                if arm != 'none-late':
                    n = 240 if arm == 'full' else size
                    require(e['ok'] and e['n']==n and e['shape']=='exact' and e['eom']
                            and j['marker']==(-1 if arm=='legacy' else 8*n), 'valid control')
                    continue
                require(r['stop']==611724, 'cut position')
                if side == 'whole' or 'finish' in rec:
                    require((j['sig'],j['whole'],j['seen'])==(446,288,3), 'extent')
                if bad is None:
                    require(e['shape']=='prefix' and e['n']==180 and e['ok'] and not e['eom']
                            and j['marker']==-1, 'prefix')
                else:
                    require(not e['ok'] and e['n']==240 and e['overlap_bit_errors']==bad
                            and j['marker']==1920 and e['sequence'], 'corrupt rejection')
            if arm=='none-late' and errors[1] is None:
                f = r['stream']['finish']
                require((f['fed'],f['bits'],f['scanned'],f['shadow'])==(2,2880,-1,-1),'pre-trim scan')
                b, = r['blocks']
                require(b['last'] and b['passed'] and not b['eom'] and not b['before_finish'],
                        'passing terminal')
            require(not any(b['passed'] and b['wrong'] for b in r['blocks']), 'block integrity')
    print('659: 16 paired inputs, 12 exact controls, 2 stream and 1 file incomplete successes')


if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
