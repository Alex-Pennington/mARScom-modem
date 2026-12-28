"""Report disjoint 300S shadow results separately from actual stock verdicts."""
import sys
from agreement691 import grade, require, test
from check689 import read, study
from noise692 import CASES


def rows(path):
    data = read(path)
    roster = [(t,s,k) for t,s in CASES for k in study.PHASE]
    require(len({r['pcm'] for r in data})==len(roster),'inventory')
    for r,key in zip(data,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==key,'identity')
        b = r['blocks'][3]
        require(len(b['raw'])==len(b['next'])==720,'raw')
        yield r


def check(path):
    test()
    for r in rows(path):
        b = r['blocks'][3]
        score,lo,hi,act,old,regions,new,changed = grade(r)
        require(changed==old-sum(regions)+2*new,'accounting')
        require(not any(x['bits'] for x in r['blocks'][:3]),'nonempty prior errors')
        print(r['seed'],r['label'],int(b['passed']),score,lo,hi,act,old,regions,
              new,changed,*[(int(r[k]['ok']),r[k]['overlap_bit_errors'],
                            r[k]['sequence'],r[k]['n']) for k in ('stream','whole')])


if __name__=='__main__':
    check(sys.argv[1])
