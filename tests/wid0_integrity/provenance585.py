# SPDX-License-Identifier: GPL-3.0-or-later
"""Retained native WID 0 SHORT archive: correct-endpoint payload provenance.

Read-only, no receiver invocation, waveform scoring, candidate choice or trace
write. Output aggregates only. The input directory contains authorized
trace529 format cases (receiver, reference, ready, audio, stock.<block>).
All counters are descriptive, not a statistical acceptance panel. Missing
inputs and invalid snapshots are separately counted; never treat them as
decoder misses. No payload bits, case identifiers or waveform hashes emitted.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import tempfile
from pathlib import Path
import numpy as np

MARK = np.unpackbits(np.frombuffer(bytes.fromhex("4b65a5b2"), dtype=np.uint8))

def bits(s):
    return np.unpackbits(np.frombuffer(bytes.fromhex(s.strip()), dtype=np.uint8))

def digest(p):
    with p.open("rb") as f:
        h=sha256()
        while buf:=f.read(1<<20):
            h.update(buf)
    return h.hexdigest()

def inspect(folder):
    t,order,noise,sha,rows=json.loads((folder/"receiver").read_text())
    if len(rows)!=1: return "multirow",None
    if not (folder/"audio").is_file() or not (folder/"ready").is_file():
        return "missing_receipt",None
    if digest(folder/"audio")!=sha or (folder/"ready").read_text().strip()!=sha:
        return "digest_mismatch",None
    r=rows[0]
    if not r[2]: return ("null_no_eom" if t[8]=="null" else "no_eom"),None
    if t[8]=="null": return "null_eom",None
    if not all(r[:2]): return "acquisition_or_id_invalid",None
    ref=bits((folder/"reference").read_text()); delivered=bits(r[-1])
    if r[3]!=len(ref) or len(delivered)!=len(ref): return "different_endpoint",None
    if not all((folder/f"stock.{i}").is_file() for i in range(r[4])):
        return "missing_committed_trace",None
    trace=[];meta=[]
    for i in range(r[4]):
        a=np.fromfile(folder/f"stock.{i}",dtype="<f8",count=127)
        if len(a)!=127 or a[0]!=i or not np.isfinite(a).all() or not np.isin(a[7:],(0,1)).all():
            return "invalid_trace",None
        trace.append(a[7:].astype(np.uint8).reshape(3,40));meta.append(a[:7])
    if not trace: return "invalid_trace",None
    a=np.concatenate(trace,axis=1)
    if len(ref)+len(MARK)>a.shape[1] or not np.array_equal(a[2,:len(ref)],delivered) or not np.array_equal(a[2,len(ref):len(ref)+len(MARK)],MARK):
        return "trace_payload_marker_mismatch",None
    # Use the final true payload extent, not the marker or padding, for every
    # pass and block. The marker/committed correspondence is validated above.
    e=a[:,:len(ref)]!=ref
    pats=4*e[0].astype(int)+2*e[1].astype(int)+e[2].astype(int)
    stats=Counter();wrong_blocks=[];first_wrong_pass=set()
    for i,j in enumerate(range(0,len(ref),40)):
        z=e[:,j:j+40]; m=meta[i]; q=float(m[5]); alt=bool(m[6]); delay=int(m[1])
        # This is the source eligibility predicate (not proof that recover()
        # ran with the measured delay); actual changes independently visible.
        eligible=(.25<=q<.32 and alt and delay!=0)
        stats["blocks"]+=1
        stats["partial_payload_blocks"]+=int(z.shape[1]<40)
        stats["eligible_by_trace"]+=eligible
        stats["payload_changes_final"]+=int(np.any(z[1]!=z[2]))
        stats["pass0_bad_blocks"]+=int(z[0].any())
        stats["pass1_bad_blocks"]+=int(z[1].any())
        stats["pass2_bad_blocks"]+=int(z[2].any())
        if z[2].any():
            wrong_blocks.append(i)
            stats["wrong_eligible_by_trace"]+=eligible
            stats["wrong_no_eligibility"]+=not eligible
            stats["wrong_all_three_payload_equal"]+=int(np.array_equal(z[0],z[1]) and np.array_equal(z[1],z[2]))
            stats["wrong_refined_equals_final_payload"]+=int(np.array_equal(z[1],z[2]))
            stats["wrong_before_marker_block"]+=int((i+1)*40<=len(ref))
            stats["wrong_partial_payload_block"]+=int(z.shape[1]<40)
            stats["wrong_first_pass_exact"]+=int(not z[0].any())
            stats["wrong_refined_pass_exact"]+=int(not z[1].any())
            stats["wrong_final_payload_changes"]+=int(np.any(z[1]!=z[2]))
            for k in np.unique(pats[j:j+40]):
                if int(k)&1:first_wrong_pass.add(int(k))
    stats["payload_bits"]=len(ref)
    for k,n in enumerate(np.bincount(pats,minlength=8)):
        stats[f"pattern_{k:03b}"]+=int(n)
    stats["wrong_cases_adjacent_blocks"]=int(any(y==x+1 for x,y in zip(wrong_blocks,wrong_blocks[1:])))
    stats["wrong_cases_with_full_payload_block"]=int(any((i+1)*40<=len(ref) for i in wrong_blocks))
    stats["wrong_cases_with_all_three_persistent_bit"]=int(7 in first_wrong_pass)
    stats["wrong_cases_with_refined_introduced_retained_bit"]=int(3 in first_wrong_pass)
    stats["wrong_cases_with_final_introduced_or_reintroduced_bit"]=int(1 in first_wrong_pass or 5 in first_wrong_pass)
    stats["wrong_cases_first_pass_exact"]=int(bool(wrong_blocks) and not e[0].any())
    stats["wrong_cases_refined_pass_exact"]=int(bool(wrong_blocks) and not e[1].any())
    stats["wrong_cases_with_any_no_eligibility"]=int(stats["wrong_no_eligibility"]>0)
    stats["wrong_cases_first_damage_no_eligibility"]=int(bool(wrong_blocks) and not (.25<=float(meta[wrong_blocks[0]][5])<.32 and bool(meta[wrong_blocks[0]][6]) and int(meta[wrong_blocks[0]][1])!=0))
    stratum=(tuple(t[1:9]),order)
    assert sum(stats[f"pattern_{k:03b}"] for k in range(8))==len(ref)
    assert sum(stats[f"pattern_{k:03b}"] for k in (1,3,5,7))==int(e[2].sum())
    return ("wrong_complete" if e[2].any() else "exact_complete"),(stats,stratum)

def self_test():
    # Deterministic format fixture, not native DSP evidence. Two payload
    # blocks (40+8 bits) plus marker; deliberately change one final bit in
    # the partial block, one refined bit repaired, and one recovered bit.
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp); ref=np.zeros(48,dtype=np.uint8)
        raw=np.concatenate([ref,MARK]); trace=np.tile(raw,(3,1))
        trace[0,2]=1; trace[1,5]=1; trace[2,42]=1
        (f/"reference").write_text(np.packbits(ref).tobytes().hex())
        (f/"audio").write_bytes(b"deterministic format unit test")
        sha=digest(f/"audio");(f/"ready").write_text(sha)
        t=[1,-3,75,20,1,0,450,2550,"dual","0"]
        r=[1,1,1,48,2,1,1,np.packbits(trace[2,:48]).tobytes().hex()]
        def receipt(): (f/"receiver").write_text(json.dumps([t,1,2,sha,[r]]))
        def write_trace():
            for i in range(2):
                np.r_[i,8,0,0,0,.30 if i==0 else .40,1,trace[:,40*i:40*(i+1)].ravel()].astype("<f8").tofile(f/f"stock.{i}")
        receipt();write_trace()
        label,row=inspect(f);s,_=row
        assert label=="wrong_complete" and s["pattern_001"]==1 and s["pattern_010"]==1 and s["pattern_100"]==1
        assert s["pattern_000"]==45 and s["wrong_partial_payload_block"]==1 and s["wrong_no_eligibility"]==1
        trace[2,42]=0; r[-1]=np.packbits(trace[2,:48]).tobytes().hex()
        receipt();write_trace();assert inspect(f)[0]=="exact_complete"
        trace[2,48]^=1;write_trace();assert inspect(f)[0]=="trace_payload_marker_mismatch"
        (f/"ready").write_text("bad");assert inspect(f)[0]=="digest_mismatch"
        (f/"ready").write_text(sha);r[2]=0;t[8]="null";receipt();assert inspect(f)[0]=="null_no_eom"
        (f/"audio").unlink();assert inspect(f)[0]=="missing_receipt"
    print("format checks passed (not DSP evidence)")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("archive",type=Path,nargs="?");ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:
        self_test()
        return
    if a.archive is None: ap.error("archive is required unless --self-test")
    counts=Counter();stats=defaultdict(Counter);strata=defaultdict(Counter)
    for f in sorted(a.archive.glob("*/receiver")):
        try: label,row=inspect(f.parent)
        except (OSError,ValueError,IndexError,TypeError): label,row="invalid_record",None
        counts[label]+=1
        if row:
            s,g=row
            stats[label].update(s);strata[g][label]+=1
    common=[c for c in strata.values() if c["wrong_complete"] and c["exact_complete"]]
    print(json.dumps(dict(counts=counts,groups=len(strata),same_settings_groups=len(common),
          wrong_in_common=sum(c["wrong_complete"] for c in common),exact_in_common=sum(c["exact_complete"] for c in common),
          aggregate={k:dict(sorted(v.items())) for k,v in stats.items()}),sort_keys=True,indent=2))

if __name__=="__main__":main()
