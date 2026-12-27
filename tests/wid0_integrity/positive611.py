# SPDX-License-Identifier: GPL-3.0-or-later
"""611: one authorized retained beneficial overwrite only, never a panel replay.

Provenance/receipt selection is read-only. No identifiers, hash, bytes,
recordings or candidate words leave the private archive/scratch.
"""
import argparse, collections, json, os, subprocess
from pathlib import Path
import numpy as np
import provenance585 as base
import eligibility587 as inventory
import recovery603 as rec
import timing599 as t

def select(root):
    sel=[];n=0
    for f in sorted(root.glob('*/receiver')):
        n+=1
        try:label,row=inventory.record(f.parent)
        except (OSError,ValueError,TypeError,IndexError):continue
        if label!='exact_complete':continue
        for b in row[1]:
            if b['errors'][1:]==[17,0]:
                sel.append((f.parent,b['i'],b['errors']))
    # Unique previously inventoried changed-to-exact control, no new selection.
    if len(sel)!=1:
        return None,dict(records=n,verified_unique=False,matching_controls=len(sel))
    return sel[0],dict(records=n,verified_unique=True,matching_controls=1)

def run(root,exe):
    selected,summary=select(root)
    if selected is None:return summary
    folder,block,errors=selected
    _,_,_,want,rs=json.loads((folder/'receiver').read_text());r=rs[0]
    assert base.digest(folder/'audio')==want==(folder/'ready').read_text().strip()
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    env.update(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1')
    a=subprocess.run([exe,folder/'audio'],env=env,check=True,capture_output=True,text=True)
    env['SINDRI_REC603']='1'
    b=subprocess.run([exe,folder/'audio'],env=env,check=True,capture_output=True,text=True)
    assert a.stdout==b.stdout
    assert a.stderr.splitlines()==[l for l in b.stderr.splitlines() if not l.startswith(('Q603 ','V603 ','Z603 '))]
    got=t.b.parse_result(a.stdout);summary.update(trace_identity=True,receiver_matches_archive=got==[*r[:5],r[-1]])
    if not summary['receiver_matches_archive']:return summary
    st,sy,words,hs=t.prev.parse(b.stderr)
    matched=0
    for j in range(r[4]):
        if j not in words:continue
        old=np.fromfile(folder/f'stock.{j}',dtype='<f8',count=127)
        tr=np.array([[int(v)for v in x]for x in words[j]['bits']])
        if np.array_equal(old[7:].reshape(3,40),tr) and int(old[6])==words[j]['alt']:
            matched+=1
    summary.update(committed_blocks=r[4],matched_archive_words=matched)
    if matched!=r[4]:return summary
    ref=base.bits((folder/'reference').read_text())
    assert t.prev.errors(words,ref,block)==errors
    calls=[];sig={};detail=collections.defaultdict(list)
    for line in b.stderr.splitlines():
        z=line.split()
        if not z:continue
        if z[0]=='Q603':
            bi,pos=map(int,z[1:3]);sig[pos]=(bi,float(z[3]),int(z[4]),float(z[5]),int(z[6]))
        elif z[0]=='Z603':
            detail[int(z[1]),z[2]].append((int(z[3]),float(z[4]),float(z[5]),float(z[6]),int(z[7]),int(z[8])))
        elif z[0]=='V603':
            pos=int(z[1]);bi,q,alt,tau,delay=sig[pos];assert tau==float(z[2]) and delay==int(z[3])
            if bi!=block:continue
            orig,win=z[4:6];assert orig!=win
            scores=[]
            for word,full in zip((orig,win),map(float,z[6:8])):
                zz=detail[pos,word][:3]
                assert len(zz)==3 and all(v[4]==v[5] for v in zz)
                assert abs(max(x[1] for x in zz)-full)<1e-11
                choice=max(zz,key=lambda x:x[2])
                scores.append(dict(full=full,train=choice[2],held=choice[3],valid_windows=choice[4]))
            calls.append(dict(errors=errors,changed=True,scores=scores,rank=int(z[8]),ranked_count=int(z[9])))
    summary['native_positive_calls']=len(calls)
    if len(calls)==1:
        summary['positive_call']=calls[0]
    return summary

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--archive',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--prepared',type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.prepared:exe=a.prepared.resolve()/'probe'
    else:rec.build(a.root.resolve(),o,None);exe=o/'probe'
    print(json.dumps(run(a.archive.resolve(),exe),sort_keys=True,indent=2))
if __name__=='__main__':main()
