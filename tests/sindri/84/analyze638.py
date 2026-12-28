#!/usr/bin/env python3
"""Recheck the frozen 638 records without invoking any receiver. Print aggregates."""
import json
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from wrong638 import check, digest, projection, roster, sha, PROFILES, VARIANTS

MARKER = bytes.fromhex("d2a6a54d")


def read(path):
    return json.loads(path.read_text())


def unpack(data):
    return np.unpackbits(np.frombuffer(data, "u1"), bitorder="little")


def encode(bits):
    # Actual constants.h masks, positive soft input denotes a zero.
    state = 0
    out = []
    for bit in bits:
        state = (state >> 1) | (int(bit) << 6)
        out.extend((state & mask).bit_count() & 1 for mask in (0x5b, 0x79))
    return np.array(out, dtype="i4")


def differences(bits, truth):
    assert len(bits) >= len(truth) == 4128
    bad = np.flatnonzero(bits[:len(truth)] != truth)
    return dict(payload=int((bad < 4096).sum()), marker=(bad[bad >= 4096]-4096).tolist(),
                first=int(bad[0]) if len(bad) else None,
                blocks=np.histogram(bad[bad < 4096], bins=[0,1440,2880,4096])[0].tolist())


def decode(exe, q, mode="decode"):
    raw = subprocess.check_output([exe,mode],input=q.tobytes())
    bits = np.frombuffer(raw,"u1")
    assert len(bits)*2 == len(q) and np.all(bits <= 1)
    return bits


def path_support(q, expected, competing):
    # Half of (competing cost - true cost). Positive favors truth.
    a,b = encode(expected),encode(competing[:len(expected)])
    i = a != b
    return [int(i.sum()),int((q[:len(a)][i]*(1-2*a[i])).sum())]


def inspect(exe, folder, profile, variant, msg, truth):
    events = [s.split() for s in (folder/"events").read_text().splitlines()]
    # A rejected recording may try another acquisition. Match host bytes,
    # private verdict, EOM and the rounding of the public MF quality field.
    data = (folder/"judged").read_bytes()
    candidates = []
    start = offset = 0
    for i,e in enumerate(events):
        if e[0] != "END":
            continue
        n = int(e[7])
        judged = data[offset:offset+n]
        if (judged == bytes.fromhex(msg["data"]) and bool(int(e[6])) == msg["accepted"]
                and bool(int(e[5])) == msg["eom"]
                and (profile=="ML" or abs(float(e[8])-msg["quality"])<=0.05001)):
            candidates.append((start,i,judged))
        start = i+1
        offset += n
    assert len(data)==offset and len(candidates)==1,folder
    start,end,judged = candidates[0]
    prior,first,e = events[:start],events[start:end],events[end]
    foff = sum(int(v[1]) for v in prior if v[0]=="FEC")
    boff = sum(int(v[2]) for v in prior if v[0]=="FEC")
    loff = sum(int(v[3]) for v in prior if v[0]=="PASS")
    assert e[1:3]==["2400","30"] and int(e[12])==(variant=="short")
    records = [v for v in first if v[0]=="FEC"]
    nf,nb = map(int,records[0][1:])
    q = np.fromfile(folder/"fec","i1",count=nf,offset=foff)
    actual = np.fromfile(folder/"bits","u1",count=nb,offset=boff)
    assert len(actual)==nb and len(q)==nf
    bits = decode(exe,q)
    assert np.array_equal(bits[:nb],actual)
    retry_diff = None
    if len(records)>1:
        # Recording retried only the whole signal blocks. Check that retry too.
        assert len(records)==2 and profile=="MF"
        k,n = map(int,records[1][1:])
        retry = np.fromfile(folder/"fec","i1",count=k,offset=foff+nf)
        retry_diff = int(np.count_nonzero(retry!=q[:k]))
        decoded = np.fromfile(folder/"bits","u1",count=n,offset=boff+nb)
        assert np.array_equal(decode(exe,retry),decoded)
        assert np.packbits(decoded,bitorder="little").tobytes()[:len(judged)]==judged
    if int(e[4]):
        assert np.packbits(actual[:4096],bitorder="little").tobytes()==judged
        assert int(e[3])==4096 and np.array_equal(actual[4096:4128],truth[4096:])
    elif profile=="ML":
        assert int(e[3])<0
    acq, = [v for v in first if v[0] in ("FILE","LIVE")]
    out = dict(attempt=1+sum(v[0]=="END" for v in prior),acq=acq,steps=[s[1:] for s in first if s[0]=="STEP"],end=e[3:12],
               retry_changes=retry_diff,fec_bits=nf,raw=differences(actual,truth),effective_bytes=len(judged))
    coded = encode(truth)
    err = np.flatnonzero((q[:8256] != 0) & ((q[:8256] < 0) != coded))
    out["coded_hard_errors"] = np.histogram(err, bins=[0,2880,5760,8256])[0].tolist()
    out["coded_erasures"] = int((q[:8256]==0).sum())
    if variant=="short":
        ps = [v for v in first if v[0]=="PASS"]
        assert len(ps)==(4 if profile=="MF" else 4*(nf//2880))
        assert all(int(v[1])==i%4 and int(v[2])==i//4 and int(v[3])==4*nf//len(ps)
                   for i,v in enumerate(ps))
        llr = np.fromfile(folder/"llr","<f4",count=4*nf,offset=4*loff)
        assert np.isfinite(llr).all()
        llr = llr.reshape(-1,4,4*nf//len(ps)).transpose(1,0,2).reshape(4,nf)
        quant = np.clip(llr*8,-127,127).astype("i1")
        assert np.array_equal(quant[-1],q)
        out["span"] = [v[4:6] for v in ps[::4]]
        out["passes"] = []
        for w in quant:
            decoded = decode(exe,w)
            out["passes"].append([differences(decoded,truth)["payload"],
                                  len(differences(decoded,truth)["marker"]),
                                  path_support(w,truth,actual)])
        if folder.parent.name=="Q401-fade":
            # No additional input, compare the terminal-best path for three
            # full blocks (no future blocks) against the 35-bit traceback.
            out["full3"] = differences(decode(exe,q[:8640],"full"),truth)
        if profile=="ML" and e[13]=="0":
            with (folder/"symbols").open("rb") as stream:
                extent = subprocess.check_output([exe,"extent"],stdin=stream,text=True)
            out["extent"] = list(map(int,extent.split()))
            if e[3]=="-1":
                assert len(judged)==out["extent"][3]*180
    return out


def analyze(root, prep):
    check(root,prep)
    sys.path[:0]=[str(prep/"study"),str(prep),str(root/"sources/mARScom-modem/conformance")]
    import plan, score
    exe = root/"check638"
    results = {}
    for row in roster(prep,plan):
        name = row["id"]
        case = root/"cases"/name
        meta = read(case/"input.json")
        msg = plan.payload(row)
        assert digest(msg)==meta["payload_sha256"]==row["payload_sha256"]
        with wave.open(str(case/"audio.wav"),"rb") as w:
            assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,48000,meta["frames"])
            pcm = w.readframes(w.getnframes())
        assert sha(case/"audio.wav")==meta["wav"] and digest(pcm)==meta["pcm"]==meta["adapters"]["ML"]
        assert sha(case/"iq.cf32")==meta["adapters"]["MF"]
        if msg:
            clean, = case.glob("clean/*/clean16.wav")
            assert sha(clean)==meta["clean16_sha256"] and (case/"in.bin").read_bytes()==msg
        entry = dict(inputs={k:meta.get(k) for k in ("payload_sha256","clean16_sha256","wav","pcm","fir","adapters")})
        for p in PROFILES:
            details = []
            for v in VARIANTS:
                key = p+"-"+v
                nd,td = (case/(key+"-"+b) for b in ("native","trace"))
                n,t = (read(d/"received.json") for d in (nd,td))
                assert projection(p,n)==projection(p,t)
                for d,r in ((nd,n),(td,t)):
                    assert read(d/"score.json")==score.evaluate(p,v,r,msg,row,meta["frames"])
                s = read(nd/"score.json")
                raw = b"".join(bytes.fromhex(m["data"]) for m in n["messages"])
                assert digest(raw)==s["delivered_sha256"]
                assert sum((a^b).bit_count() for a,b in zip(raw,msg))==s["overlap_bit_errors"]
                assert (s["missing"],s["extra"])==(max(0,len(msg)-len(raw)),max(0,len(raw)-len(msg)))
                rec = entry[key] = dict(score=s,cost=n["cost"])
                if p=="ML":
                    rec.update(clock=n["clock"],blocks=n["blocks"],ends=n["ends"],fallbacks=n["fallbacks"])
                if not msg:
                    assert not raw and not s["false_complete"] and not n["messages"]
                    continue
                m, = n["messages"]
                assert s["payload_exact"]==(raw==msg and m["complete"] and s["ordered"])
                assert s["accepted_wrong"]==(m["complete"] and m["accepted"] and not s["payload_exact"])
                assert s["candidate_active"]==(v=="short")
                z = rec["trace"] = inspect(exe,td,p,v,m,unpack(msg+MARKER))
                details.append(z)
            if msg:
                a,b = (case/(p+"-"+v+"-trace")/"symbols" for v in VARIANTS)
                x,y = a.read_bytes(),b.read_bytes()
                assert min(len(x),len(y))>=4320*8
                entry[p+"-aligned"] = dict(same_start=details[0]["acq"]==details[1]["acq"],
                                           same_steps=details[0]["steps"]==details[1]["steps"],
                                           initial_4320_equal=x[:4320*8]==y[:4320*8])
        results[name]=entry
    assert len(results)==len({e["inputs"]["wav"] for e in results.values()})==7
    # Named diagnostic signatures at the pinned local inputs. A different
    # signature needs investigation before reusing this attribution.
    for k in ("Q401","fresh1","fresh2"):
        assert results[k+"-clean"]["inputs"]["wav"]==results[k+"-fade"]["inputs"]["clean16_sha256"]
        for p in PROFILES:
            for v in VARIANTS:
                s = results[k+"-clean"][p+"-"+v]["score"]
                assert s["strict_exact"] and s["accepted"]
    q = results["Q401-fade"]
    assert all(q["ML-aligned"].values()) and all(q["MF-aligned"].values())
    ml = q["ML-short"]
    assert not q["ML-stock"]["score"]["accepted"] and not q["ML-stock"]["score"]["payload_exact"]
    assert ml["score"]["accepted_wrong"] and ml["score"]["ordered"] and ml["score"]["complete"]
    assert not ml["score"]["eom"] and ml["score"]["missing"]==152 and not ml["score"]["overlap_bit_errors"]
    assert ml["trace"]["extent"][1:]==[84,85,2] and ml["trace"]["raw"]["marker"]==[28,31]
    assert ml["trace"]["raw"]["blocks"]==[0,0,293] and ml["trace"]["raw"]["first"]==2894
    assert [v[1:2]+v[4:] for v in ml["blocks"]]==[[0,0,1,170],[1,0,1,180],[2,0,0,10],[1,1,1,0]]
    assert ml["ends"][0][2:]==[0,1] and ml["trace"]["end"][:5]==["-1","0","0","1","360"]
    assert q["MF-short"]["score"]["overlap_bit_errors"]==349 and q["MF-short"]["score"]["eom"]
    assert not q["MF-short"]["score"]["accepted"]
    for name in ("fresh1-fade","fresh2-fade"):
        for p in PROFILES:
            assert not results[name][p+"-stock"]["score"]["strict_exact"]
            assert results[name][p+"-short"]["score"]["strict_exact"]
    return results


if __name__=="__main__":
    assert __debug__ and sys.byteorder=="little"
    print(json.dumps(analyze(*[Path(s).resolve() for s in sys.argv[1:]]),indent=2,allow_nan=False))
