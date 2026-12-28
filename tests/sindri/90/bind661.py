"""Read-only I16 evidence audit. Never use fixture identity as a receiver feature."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import check657
import check659
from survey654 import require


def reason(seq, detected):
    require(not seq or detected, 'inconsistent marker flags')
    return 'sequence' if seq else 'heuristic' if detected else 'absent'


def bind(rows):
    # 653 runs one message per process. Wire events do not contain a packet ID.
    # Join inside each recording by position and validate lengths and ordering.
    by_packet = defaultdict(list)
    scoped = {}
    events = Counter()
    for r in rows:
        t = r['trace']
        if r['arm']=='silence':
            require(not t['messages'],'silence')
            continue
        m, = t['messages']
        trace = t['trace']
        native,host,close = [[e for e in trace if e['tag']=='L637'+tag]
                             for tag in ('NATIVE','HOST','CLOSE')]
        n,h,c = (x[0] for x in (native,host,close))
        require(len(native)==len(host)==len(close)==1 and trace[-1]==c and
                trace.index(n)<trace.index(h) and all(e['id']==n['id'] for e in trace),
                'trace identity')
        wire = [e for e in trace if e['tag']=='L637WIRE']
        require([(e['len'],e['ord']) for e in wire]==[tuple(x[:2]) for x in m['chunks']]
                and len(set(m['packets']))==len(m['packets'])==len(wire),'packet inventory')
        require([e['ord'] for e in wire]==[1]+[3]*(len(wire)-2)+[4] and c['last']
                and m['complete'],'packet framing')
        require(sum(e['len'] for e in wire)==n['bytes']==h['bytes']==c['bytes']
                ==len(bytes.fromhex(m['data'])) and n['ok']==h['ok']==m['accepted']
                ==(c['verdict']==1) and n['seq']==m['eom'],'bytes or quality')
        prior = sum(e['len'] for e in trace[:trace.index(n)] if e['tag']=='L637WIRE')
        require(prior==n['prior_delivered'],'prior bytes')
        last = wire[-1]
        timing = 'before' if trace.index(last)<trace.index(n) else 'after'
        mark = reason(n['seq'],n['detected'])
        pid = m['packets'][-1]
        key = (r['pcm'],n['id'],pid)
        require(key not in scoped,'ambiguous capture')
        scoped[key] = (mark,m['accepted'])
        by_packet[n['id'],pid].append(scoped[key])
        events[timing,mark,m['accepted'],last['len']] += 1
    conflicts = sum(len(set(v))>1 for v in by_packet.values())
    print('653 records, scoped, bare, conflicting bare',len(rows),len(scoped),len(by_packet),conflicts)
    for k,v in sorted(events.items()):
        print(*k,v)
    return len(scoped),len(by_packet),conflicts


def project(name, arms):
    # A failed receiver verdict is never promoted. Score only existing successes.
    table = defaultdict(Counter)
    before = 0
    for s,blocks in arms:
        before += sum(b['wrong'] and b['passed'] and b['before_finish'] for b in blocks)
        if not s['ok']:
            continue
        mark = reason(s['sequence'],s['eom'])
        last = [i for i,b in enumerate(blocks) if b['last']]
        require(last in ([],[len(blocks)-1]),'nonterminal LAST')
        require(sum(b['end']-b['offset'] for b in blocks)==s['n'],'coverage')
        shape = s['shape']
        table[mark][shape] += 1
        if last and blocks[-1]['passed']:
            table['passing_LAST'][shape] += 1
    print(name,'stream arms',len(arms),'early wrong passing blocks',before)
    for k,v in sorted(table.items()):
        print(k,dict(v))
    return table,before


if __name__=='__main__':
    a,b,c = map(Path,sys.argv[1:])
    rows = list(map(json.loads,a.read_text().splitlines()))
    summary = json.loads(b.read_text())
    lines = c.read_text().splitlines()
    check657.check(summary)
    check659.check(lines)
    ids = bind(rows)
    t,u = project('657',[(r['stream'],r['blocks']) for arms in summary.values() for r in arms.values()])
    v,w = project('659',[(r['stream']['result'],r['blocks']) for r in map(json.loads,lines)])
    require(ids==(10,4,2),'packet reuse')
    require(t['absent']==dict(exact=4,prefix=16,extension=2,corrupt=2)
            and t['heuristic']==dict(exact=2) and t['sequence']==dict(exact=24,corrupt=4)
            and t['passing_LAST']==dict(exact=28,prefix=16,extension=2,corrupt=6)
            and u==6,'657 partition')
    require(v['absent']==dict(prefix=2) and v['sequence']==dict(exact=8)
            and v['heuristic']==dict(exact=4) and not w
            and v['passing_LAST']==dict(exact=10,prefix=2),'659 partition')
