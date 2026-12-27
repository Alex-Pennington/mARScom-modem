"""613: actual native I08 confidence vs diagnostic held mini-probe residual.
Never modify decisions, variance, timing or candidate selection.
"""
import argparse,contextlib,io,json,math
from pathlib import Path
import numpy as np
import confidence610 as c

# Fresh disjoint physical groups; no existing primary or 610 seed is reused.
FRESH=((6130101,'awgn',27),(6130102,'moderate',30),
       (6130103,'poor',27),(6130104,'poor',23))
# Observations 6..54 (49 half-symbol samples, 13 complex taps).
# First 28 training rows, 6-row guard, last 15 held rows, no refit or sign selection.
TRAIN=slice(0,28); HELD=slice(34,49)
EXTRA=r'''
            if(stage==0 && fr.probe.size()>=31) {
              const long n0=2*fr.pk+fr.pbase;
              if(n0+6>=0 && n0+54<long(r.size())) {
                std::fprintf(stderr,"P613 %ld %d\n",fr.pk-k_sync,fr.pbase);
                for(int z=0;z<31;++z)
                  std::fprintf(stderr,"K613 %.17g %.17g\n",fr.probe[z].real(),fr.probe[z].imag());
                for(int z=6;z<=54;++z) {
                  const auto v=r[size_t(n0+z)];
                  std::fprintf(stderr,"Y613 %.17g %.17g\n",double(v.real()),double(v.imag()));
                }
              }
            }
'''
def build(out,root):
    c.FRESH=FRESH
    # Freeze exact stock source; reuse all 610 output/trace identity checks.
    assert c.TRACE.count('            for(int i=0;i<kDataLen;++i) {')==1
    c.TRACE=c.TRACE.replace('            for(int i=0;i<kDataLen;++i) {',EXTRA+'\n            for(int i=0;i<kDataLen;++i) {')
    c.build(root,out)
    c.run(out)

def fit(k,y):
    assert len(k)==31 and len(y)==49
    A=np.zeros((49,13),dtype=complex)
    for j,n in enumerate(range(6,55)):
        for i in range(13):
            t=n-(i-6)
            if not t%2:
                assert 0<=t//2<31
                A[j,i]=k[t//2]
    At=A[TRAIN];yt=y[TRAIN]
    # Native short-ridge scale, computed only from training observations.
    ridge=1e-6*np.mean(abs(yt)**2)
    if not np.isfinite(ridge) or ridge<=0:return None
    g=np.linalg.solve(At.conj().T@At+ridge*np.eye(13),At.conj().T@yt)
    assert np.all(np.isfinite(g))
    return A,g

def residual(A,g,y):
    v=y[HELD];pred=A[HELD]@g;den=np.vdot(v,v).real
    return float(np.vdot(v-pred,v-pred).real/den) if den>0 else None

def summary(out):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):c.summarize(out)
    allRows=[json.loads(l) for l in buf.getvalue().splitlines()]
    native={(row['file'],row['frame']):row for row in allRows if 'frame' in row}
    # Only identical nominal true first physical frames across all A/B stages.
    probes={}
    for f in sorted(out.glob('*-1.trace')):
        starts={}
        for l in f.with_suffix('.txt').read_text().splitlines():
            t=l.split()
            if t[0]=='DEL' and t[6]=='1' and t[2]=='6400S':starts[int(t[1])]=True
        cur=None
        for l in f.read_text().splitlines():
            t=l.split()
            if not t:continue
            if t[0]=='F610':
                _,st,ov,stage,j,k,lost,slip,base,sigma=t
                key=(f.stem,int(j));cur=None
                if int(st) in starts and int(ov)==0 and int(stage)==0 and key in native:
                    cur=dict(k=int(k),base=int(base),known=[],y=[])
            elif t[0]=='P613' and cur is not None:
                assert key not in probes
                cur['pk'],cur['pbase']=map(int,t[1:]);probes[key]=cur
            elif t[0]=='K613' and cur is not None:cur['known'].append(complex(*map(float,t[1:])))
            elif t[0]=='Y613' and cur is not None:cur['y'].append(complex(*map(float,t[1:])))
    result=[]
    for key,row in sorted(native.items()):
        v=probes.get(key)
        if v is None:continue
        # Physical first mini-probe immediately following this frame. No
        # observation beyond nominal transmitted first extent; 613 has <=2
        # 9-frame interleavers, and only first 31 of any mode-block probe.
        if v['pk']!=v['k']+256 or v['base']!=v['pbase']:continue
        k=np.array(v['known']);y=np.array(v['y'])
        p=fit(k,y)
        if p is None:continue
        A,g=p;held=residual(A,g,y)
        prior=None
        u=probes.get((key[0],key[1]-1))
        if u is not None and u['pbase']==v['pbase'] and u['pk']+287==v['pk']:
            a=fit(np.array(u['known']),np.array(u['y']))
            if a is not None:prior=residual(A,a[1],y)
        row.update(local_held=held,prior_held=prior)
        result.append(row)
    with (out/'held613.jsonl').open('x') as f:
        for row in allRows:
            if 'frame' not in row:f.write(json.dumps(row)+'\n')
        for row in result:f.write(json.dumps(row)+'\n')
    print('matched native',len(native),'held',len(result),'adjacent',sum(r['prior_held'] is not None for r in result))
    for j in range(4):
        q=[r['stage'][j] for r in result]
        print(j,'lost',sum(r['lost'] for r in q),'wrong',sum(r['symbol_wrong'] for r in q),
           'distress',sum(r['symbol_wrong']>=64 for r in q),
           'under',sum(r['actual']>=4*r['pred'] for r in q))
    for metric in ['local_held','prior_held']:
        rr=[r for r in result if r[metric] is not None]
        for label,pred in [('B1>=64',lambda s:s[1]['symbol_wrong']>=64),
                         ('B1 residual>=4x',lambda s:s[1]['actual']>=4*s[1]['pred']),
                         ('B1>=64 B3<64',lambda s:s[1]['symbol_wrong']>=64 and s[3]['symbol_wrong']<64)]:
            a=[r[metric] for r in rr if pred(r['stage'])]
            b=[r[metric] for r in rr if not pred(r['stage'])]
            if a and b:
                auc=np.mean([float(x>y)+.5*float(x==y) for x in a for y in b])
                print(metric,label,len(a),np.min(a),np.median(a),np.max(a),len(b),np.min(b),np.median(b),np.max(b),'auc',auc)
            else: print(metric,label,len(a),len(b),'no comparison')

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=('run','summarize'),required=True);z=a.parse_args()
    out=z.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if z.phase=='run':build(out,z.root.resolve())
    else:summary(out)
if __name__=='__main__':main()
