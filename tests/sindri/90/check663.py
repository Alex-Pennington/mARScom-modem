"""Reproduction of observed baseline defects only. No acceptance threshold tuning."""
import json
from pathlib import Path
import sys

from release663 import CASES, PHASE, require

# 300S block 3, 150S blocks 7 and 8. Mismatches at release and local margins in dB.
EXPECTED = {
    7000040: [(60,.15877),(67,.49221)],
    6630101: [(72,.68411),(59,.13434)],
    6630102: [(70,-.35268),(74,.23880)],
    7000025: [(39,-1.05925),(13,-.70225)],
    6630201: [(38,-1.04097),(15,-.41009)],
    6630202: [(35,-1.52565),(15,-1.37101)],
}


def check(lines):
    rows = [json.loads(s) for s in lines]
    require(len(rows)==len({r['pcm'] for r in rows})==24,'PCM inventory')
    early = []
    for r,(task,seed,label) in zip(rows,((t,s,l) for t,s in CASES for l in PHASE),strict=True):
        require((r['task'],r['seed'],r['label'])==(task,seed,label),'enrollment')
        fast = '300S' in task
        b = r['blocks']
        require(len(b)==(11 if fast else 22),'block count')
        for i,x in enumerate(b):
            if x['passed'] and x['before_finish']:
                require(x['decided']>=(i+1)*x['width'] and x['mismatches']>=0,'partial FEC')
                early.append(x)
        j = 3 if fast else 8
        a = b[j]
        require(a['before_finish'] and a['decided']==866 and a['span']>25,'release')
        control = label in ('full','dip-full')
        accepted = control or (fast and (seed,label)!=(6630102,'step-full'))
        for side in ('whole','stream'):
            e = r[side]
            require(e['n']==240 and e['ok']==accepted and e['sequence']==1,'native result')
            if control:
                require(e['shape']=='exact','paired control')
        if control:
            require(a['passed'] and not a['mismatches'] and not any(x['bits'] for x in b),'control')
            continue
        count,margin = EXPECTED[seed][PHASE.index(label)-1]
        require(abs(a['margin']-margin)<.0001 and a['mismatches']==count,'quality')
        if fast:
            require(a['passed']==accepted and a['wrong'] and
                    sum(len(x['bits']) for x in b)==len(a['bits']),'300S localization')
        else:
            bleed = seed==7000025 and label=='step-full'
            prev = b[7]
            require(not a['passed'] and prev['passed'] and prev['before_finish']
                    and prev['margin']==39.5 and prev['decided']==776 and
                    prev['bits']==([717,719] if bleed else []) and
                    prev['mismatches']==(3 if bleed else 0),'150S boundary')
    wrong = [x for x in early if x['wrong']]
    require(len(early)==389 and len(wrong)==6 and
            max(x['mismatches'] for x in early if not x['wrong'])==1,'early partition')
    print('663 reproduced 24 captures, 389 early passes, six wrong including three on new seeds')


if __name__=='__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
