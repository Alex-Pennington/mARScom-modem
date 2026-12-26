"""Summarize paired eom555.py logs without retaining payloads in Git.

No baseline timing threshold. Reports failures rather than silently accepting
net counts. Compare each case and policy; policies share inputs, not trials.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics

from eom555 import PRIMARY, CONTROLS, TARGETS

def rows(path, arm, cells):
    out={}
    for family,snr,seed in cells:
        for l in (path/f'{arm}-{seed}.jsonl').read_text().splitlines():
            r=json.loads(l)
            key=(r['test'],r['seed'],r['arm'])
            assert key not in out and r['snr']==snr
            out[key]=r
    return out

def category(r,p):
    if r[p+'_clean']:
        return 'exact' if r[p+'_exact'] else 'wrong'
    if r['first_end_s' if p=='first' else 'second_start']==-1:
        return 'missing'
    return 'rejected_exact' if r[p+'_exact'] else 'rejected_nonexact'

def audit(a,b,tag):
    assert a.keys()==b.keys()
    for arm in (-1,0,1):
        keys=[k for k in a if k[2]==arm]
        costs=[b[k]['decode_cpu_ms']-a[k]['decode_cpu_ms'] for k in keys]
        report=dict(panel=tag,policy=arm,cases=len(keys),
                    extra_clean=[sum(d[k]['extra_clean'] for k in keys) for d in (a,b)],
                    report_count=[sum(d[k]['burst_count'] for k in keys) for d in (a,b)],
                    cpu_delta_median_ms=round(statistics.median(costs),3),
                    cpu_delta_max_ms=round(max(costs),3))
        for prefix in ('first','second'):
            x={k:category(a[k],prefix) for k in keys}
            y={k:category(b[k],prefix) for k in keys}
            trans=Counter(x[k]+'->'+y[k] for k in keys)
            report[prefix]=dict(baseline=Counter(x.values()),candidate=Counter(y.values()),
                transitions=trans,
                lost_clean=[k[:2] for k in keys if x[k]=='exact' and y[k]!='exact'],
                lost_exact=[k[:2] for k in keys if a[k][prefix+'_exact'] and not b[k][prefix+'_exact']],
                new_wrong=[k[:2] for k in keys if x[k]!='wrong' and y[k]=='wrong'])
        print(json.dumps(report),flush=True)

def traces(path,arm,cells):
    data={}
    for _,_,seed in cells:
        for part in (path/f'{arm}-{seed}.trace').read_text().split('CASE ')[1:]:
            lines=part.splitlines()
            test,s,policy,n=lines[0].split()
            end=[l.split() for l in lines if l.startswith('SCORE ')]
            assert len(end)==1
            data[test,int(s),int(policy)]=(int(n),end[0][1:],lines[1:])
    return data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('primary',type=Path)
    p.add_argument('--repair',type=Path)
    p.add_argument('--edges',type=Path)
    p.add_argument('--awgn',type=Path)
    args=p.parse_args()
    path=args.repair or args.primary
    a=rows(args.primary,'baseline',PRIMARY)
    d=rows(args.primary,'dense',PRIMARY)
    audit(a,d,'primary strict rejection')
    b=rows(path,'repair',PRIMARY)
    audit(a,b,'primary transaction')
    # Frozen primary identities, not just total counts.
    for policy,expected in [(-1,21),(0,25),(1,49)]:
        keys=[k for k in a if k[2]==policy]
        assert len(keys)==72 and sum(category(a[k],'first')=='wrong' for k in keys)==7
        assert sum(category(a[k],'second')=='exact' for k in keys)==expected
        ok = (all(category(b[k],'first')!='wrong' for k in keys)
            and all(not a[k][p+'_exact'] or b[k][p+'_exact'] for k in keys for p in ('first','second'))
            and all(category(a[k],p)!='exact' or category(b[k],p)=='exact' for k in keys for p in ('first','second'))
            and all(not b[k]['extra_clean'] and category(b[k],'second')!='wrong' for k in keys)
            and all(a[k]['burst_count']==b[k]['burst_count'] for k in keys))
        print(json.dumps(dict(primary_guard=policy,passed=ok)))
    t=traces(args.primary,'baseline',PRIMARY)
    for k in sorted(a):
        if k[2]!=1 or k[1] not in TARGETS or k[0]!='continuous_earlier_block': continue
        n,s,lines=t[k]
        assert category(a[k],'first')=='wrong'
        assert int(s[0])==int(s[1])==a[k]['first_bits'] and int(s[2])==-1 and int(s[3])==0
        marks=[l.split() for l in lines if l.startswith('MARK ')]
        selected=[m for m in marks if int(m[2])==a[k]['first_bits']]
        assert selected and all(int(m[4])==64 and int(m[5])>=16 for m in selected)
        print(json.dumps(dict(target=k[1],truth_bits=n,embedded_bit=int(s[1]),
            prefix_bit_errors=int(s[3]),immediate_suffix_ones=[int(m[5]) for m in selected],
            strict=category(d[k],'first'),transaction=category(b[k],'first'),
            strict_exact=d[k]['first_exact'],transaction_bits=b[k]['first_bits'])))
    if (path/'repair-3500001.jsonl').exists():
        for cells,label in [(CONTROLS[:3],'6400 controls'),(CONTROLS[3:],'decoys')]:
            audit(rows(path,'baseline',cells),rows(path,'repair',cells),label)
    if (path/'repair-5550401.jsonl').exists():
        fresh=[('3200',s,5550001+100*i) for i,s in enumerate((24,27,30))]
        for cells,label in [(fresh,'fresh 3200'),([('6400',30,5550301)],'fresh 6400'),
                            ([('decoy',24,5550401)],'fresh decoys')]:
            audit(rows(path,'baseline',cells),rows(path,'repair',cells),label)
    for path,seed,channel in [(args.edges,5551001,'Poor'),(args.awgn,5551501,'AWGN')]:
        if path:
            for i,label in enumerate(('quiet64','quietblock','boundary','shortfill')):
                cells=[('3200',36,seed+100*i)]
                audit(rows(path,'baseline',cells),rows(path,'repair',cells),channel+' edge '+label)

if __name__=='__main__': main()
