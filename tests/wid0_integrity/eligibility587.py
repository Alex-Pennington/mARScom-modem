# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only WID 0 first-damage gate and preceding-history diagnostic.

Uses verified trace529-format retained inputs, no decode/candidate ranking.
All references used solely to label outcomes after the history feature
is computed. Does not output case identifiers, raw data or payloads.
"""
import argparse,json
from collections import Counter
from pathlib import Path
import numpy as np
import provenance585 as base

def mask(m):
    return ((1 if m[5]<.25 else 0)|(2 if m[5]>=.32 else 0)|
            (4 if not m[6] else 0)|(8 if not m[1] else 0))

def prior(meta,trace,i):
    # Two earlier *observed* blocks only; no current or future evidence,
    # predicted word truth, or tuning to an outcome. Earlier all-pass
    # agreement is observable, not a correctness proof.
    if i<2:return None
    u,v=meta[i-2:i]
    a,b=trace[i-2:i]
    agree=all(np.array_equal(x[0],x[1]) and np.array_equal(x[1],x[2]) for x in (a,b))
    risk=(v[5]<.32 or not v[6] or not v[1] or u[1]!=v[1])
    return dict(q_low=bool(v[5]<.32),no_alt=bool(not v[6]),no_delay=bool(not v[1]),
                delay_change=bool(u[1]!=v[1]),agreement=bool(agree),risk=bool(risk))

def record(folder):
    label,result=base.inspect(folder)
    if not result:return label,None
    s,g=result
    rec=json.loads((folder/'receiver').read_text())
    r=rec[-1][0];ref=base.bits((folder/'reference').read_text())
    arr=np.stack([np.fromfile(folder/f'stock.{i}',dtype='<f8',count=127) for i in range(r[4])])
    meta=arr[:,:7];trace=arr[:,7:].astype(np.uint8).reshape(-1,3,40)
    count=(len(ref)+39)//40; blocks=[]
    for i in range(count):
        history=prior(meta,trace,i)
        n=min(40,len(ref)-i*40)
        e=trace[i,:,:n]!=ref[i*40:i*40+n]
        p=4*e[0].astype(int)+2*e[1].astype(int)+e[2].astype(int)
        blocks.append(dict(i=i,mask=mask(meta[i]),history=history,
                           errors=[int(x.sum()) for x in e],
                           patterns=[int(x) for x in np.bincount(p,minlength=8)]))
    assert sum(b['errors'][2] for b in blocks)==sum(s['pattern_'+str(i)] for i in ('001','011','101','111'))
    return label,(g,blocks)

def counts(rows):
    c=Counter()
    for h in rows:
        c['rows']+=1
        if h is None:c['history_missing']+=1;continue
        for k,v in h.items():c[k]+=int(v)
        c['agreement_risk']+=int(h['agreement'] and h['risk'])
        c['agreement_no_risk']+=int(h['agreement'] and not h['risk'])
    return dict(c)

def analyze(root):
    seen=Counter();records=[]
    for f in sorted(root.glob('*/receiver')):
        try:label,r=record(f.parent)
        except (ValueError,IndexError,TypeError,OSError):label,r='invalid',None
        seen[label]+=1
        if r:records.append((label,*r))
    exact=[(g,b)for label,g,b in records if label=='exact_complete']
    wrong=[(g,b)for label,g,b in records if label=='wrong_complete']
    summary=Counter();earliest=[];bypass=[]
    for g,blocks in wrong:
        damaged=[b for b in blocks if b['errors'][2]]
        first=damaged[0]
        summary['first_mask_'+str(first['mask'])]+=1
        for b in damaged:
            summary['wrong_mask_'+str(b['mask'])]+=1
            if not b['mask']:continue
            peers=[bs[b['i']]for gg,bs in exact if gg==g and len(bs)>b['i']]
            exact_hist=[x['history']for x in peers]
            intact=[x for x in peers if x['mask']==b['mask']]
            # No selection by target outcome other than diagnostic labeling.
            # Report no masks/identities per exact peer, only aggregate.
            item=dict(first=b['i']==first['i'],block=b['i'],mask=b['mask'],
                      errors=b['errors'],patterns=b['patterns'],history=b['history'],
                      matched_exact_at_index=counts(exact_hist),
                      matched_exact_same_mask=counts(x['history']for x in intact))
            bypass.append(item)
            if item['first']:earliest.append(item)
    # Beneficial / harmful refinement comparators on all matching exact and
    # wrong strata, same prior-only predicate; not independent observations.
    shared={g for g,b in exact}&{g for g,b in wrong}
    refined={}
    for name,seq in [('exact',exact),('wrong',wrong)]:
        for improvement in ('improves','worsens','unchanged'):
            rows=[]
            for g,bs in seq:
                if g not in shared:continue
                for b in bs:
                    d=b['errors'][1]-b['errors'][0]
                    if (improvement=='improves' and d<0) or (improvement=='worsens' and d>0) or (improvement=='unchanged' and d==0):
                        rows.append(b['history'])
            refined[name+'_'+improvement]=counts(rows)
    return dict(verified=dict(seen),shared_settings_groups=len(shared),summary=dict(summary),
                bypass=bypass,earliest=earliest,refinement=refined)

def selftest():
    m=np.zeros((3,7));m[:,5]=.35;m[:,6]=1;m[:,1]=8
    t=np.zeros((3,3,40),dtype=np.uint8)
    assert prior(m,t,1)is None
    assert prior(m,t,2)==dict(q_low=False,no_alt=False,no_delay=False,delay_change=False,agreement=True,risk=False)
    m[1,1]=0;t[1,1,2]=1
    assert prior(m,t,2)['risk'] and not prior(m,t,2)['agreement']
    assert mask(m[1])==10
    m[2,5]=.25;assert mask(m[2])==0
    m[2,5]=.32;assert mask(m[2])==2
    print('format/predicate tests passed, not DSP evidence')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path,nargs='?');p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:selftest();return
    if a.archive is None:p.error('archive required')
    print(json.dumps(analyze(a.archive),sort_keys=True,indent=2))
if __name__=='__main__':main()
