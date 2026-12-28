"""Validate exact controls and first-block reliability summaries."""
from pathlib import Path
import sys
from soft671 import CASES
from survey654 import parse, require


def collect(lines,cases,labels):
    rows = [parse(line) for line in lines]
    seen = set()
    for r,(s,label) in zip(rows,((s,k) for _,s in cases for k in labels),strict=True):
        require((r['seed'],r['label'])==(s,label) and r['pcm'] not in seen,'inventory')
        seen.add(r['pcm'])
        e = r['whole']
        require(e==r['stream'] and e['detected']=='12800US' and e['compared']==0,'native parity')
        require(0<=e['minimum']<=50 and 0<=e['energy']<=1 and 0<=e['weak']<=96
                and 0<=e['saturated']<=e['first']<=e['errors'],'domain')
        require(e['bits']==(960 if label=='short' else 1920) and e['eom']
                and e['errors']==e['first'] and e['exact']==(e['errors']==0),'extent')
        if label in ('full','low','short'):
            require(e['clean'] and e['exact'],'valid control')
        print(s,label,e['clean'],e['errors'],e['saturated'],e['minimum'],e['weak'],e['energy'])
    return [r['whole'] for r in rows]


def check(lines):
    events = collect(lines,CASES,('full','short','low','95','85','65','30','00'))
    require(all(e['clean'] and not any(e['erased']) and not e['sign_errors'] for e in events),
            'clean evidence')
    require([e['errors'] for e in events]==[0,0,0,0,0,38,90,120,0,0,0,0,3,53,115,131],
            'error counts')
    require(sum(e['saturated'] for e in events)==308 and
            all(e['exact']==(e['minimum']>=4) for e in events),'calibration')
    require(events[12]['energy']>events[8]['energy'] and events[12]['weak']==0,'overlap')


if __name__=='__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
