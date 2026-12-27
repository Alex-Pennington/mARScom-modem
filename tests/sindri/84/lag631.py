#!/usr/bin/env python3
"""Known-probe-only, chronological support shadow. No RX policy changes."""
import argparse,cmath,json,math,os,random,statistics,subprocess
from pathlib import Path
from adverse629 import generate,decode,bits,scan,MARK
from grid630 import read,corr,anglewrong

LAGS=(-48,-2,-1,0,1,2,48)
def half_scores(v,ref,frames):
    out={}
    for lag in LAGS:
        scores=[]
        for f in frames:
            i=f*48
            if i+lag<0 or i+47+lag>=len(v):continue
            scores.append(corr(v[i+32+lag:i+48+lag],ref[i+32:i+48])[0])
        out[lag]=statistics.median(scores)
    return out
def winner(scores):
    r=sorted(scores,key=lambda k:scores[k],reverse=True);k=r[0]
    return k if k!=0 and scores[k]>=.25 and scores[k]-scores[0]>=.20 and scores[k]-scores[r[1]]>=.15 else None
def held(v,ref,lag):
    out={}
    for f in range(60):
        i=f*48
        if i+lag<0 or i+47+lag>=len(v):continue
        q,h=corr(v[i+32+lag:i+48+lag],ref[i+32:i+48])
        if q>=.25 and abs(h)>0:
            rot=h.conjugate()/abs(h)
            out[f]=sum(anglewrong(x,y,rot) for x,y in zip(v[i+lag:i+32+lag],ref[i:i+32]))
    return out
def score(v,ref):
    assert len(v)==len(ref)==2880
    train=half_scores(v,ref,range(0,30));confirm=half_scores(v,ref,range(30,60))
    a,b=winner(train),winner(confirm);pick=a if a is not None and a==b else None
    # Data truth used only after pick. Same frame, known pilots determine complex correction.
    zero=held(v,ref,0);selected=held(v,ref,pick if pick is not None else 0);common=zero.keys()&selected.keys()
    return dict(train=train,confirm=confirm,train_pick=a,confirm_pick=b,pick=pick,
       zero_support=32*len(zero),zero_errors=sum(zero.values()),selected_support=32*len(selected),selected_errors=sum(selected.values()),
       common_support=32*len(common),common_zero_errors=sum(zero[k] for k in common),common_selected_errors=sum(selected[k] for k in common))
def main():
    p=argparse.ArgumentParser();p.add_argument('--grid-run',type=Path,required=True);a=p.parse_args();o=a.grid_run.resolve()
    records=[json.loads(l) for l in (o/'records.jsonl').read_text().splitlines()]
    assert len(records)==8 and all(r['tx_identity'] and r['trace_identity'] for r in records)
    cases=[(r['tag'],r['snr'],False,r['native'],r['seed']) for r in records]
    for seed in (6310101,6310102):
        rn=random.Random(seed);payload=bytes(rn.randrange(256) for _ in range(200));assert scan(bits(payload)+MARK)==1600
        for lev in (None,8):
            tag=str(seed)+'-'+str(lev);work,clean,render=generate(o,'2400S',payload,tag,seed,lev)
            os.environ['SINDRI_630_STAGE']=str(work/'stage')
            subprocess.run([str(o/'txtrace'),'--mode','2400S','--lead','0.5','--tail','1.0',str(work/'payload'),str(work/'txcheck.wav')],check=True,capture_output=True)
            assert (work/'txcheck.wav').read_bytes()==(work/'clean.wav').read_bytes()
            chunk=480 if lev is None else 479
            plain=decode(o,work,payload,chunk,False);tr=decode(o,work,payload,chunk,True)
            assert all(tr[k]==plain[k] for k in plain)
            # Early native stream exit can leave a stage absent. Preserve that
            # outcome, but do not treat an unpaired vector as eligible evidence.
            stages={}
            for st in ('raw','phase','eq'):
                f,w=(work/('stage.file_'+st),work/('stage.stream_'+st))
                stages[st]=dict(file_bytes=f.stat().st_size if f.exists() else 0,
                                stream_bytes=w.stat().st_size if w.exists() else 0)
                if f.exists() and w.exists():
                    assert f.read_bytes()==w.read_bytes()
            tr.update(clean_sha256=clean,render_sha256=render,stage_coverage=stages)
            cases.append((tag,lev,True,tr,seed))
    refpilot=None
    with (o/'lag631.jsonl').open('x') as log:
        for tag,lev,fresh,native,seed in cases:
            work=o/tag;ref=read(work/'stage.tx')
            pilot=[ref[i] for i in range(len(ref)) if i%48>=32]
            if refpilot is None:refpilot=pilot
            assert len(pilot)==960 and refpilot==pilot
            eligible=all((work/('stage.'+side+'_'+st)).exists() and
                         (work/('stage.'+side+'_'+st)).stat().st_size==2880*8
                         for side in ('file','stream') for st in ('raw','phase','eq'))
            stats=None
            if eligible:
                v=read(work/'stage.file_raw');w=read(work/'stage.stream_raw');assert v==w
                stats=score(v,ref)
            result=dict(tag=tag,seed=seed,snr=lev,fresh=fresh,native=native,stats=stats)
            log.write(json.dumps(result)+'\n');log.flush()
            print(tag,'fresh',fresh,'native exact',native['fields']['whole_exact'],native['fields']['stream_exact'],stats,flush=True)
if __name__=='__main__':main()
