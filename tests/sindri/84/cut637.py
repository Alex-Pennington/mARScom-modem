#!/usr/bin/env python3
"""I16 bounded clean half-data versus actual short: native study host+MF, read-only trace."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import select
import struct
import subprocess
import sys
import threading
import time
import wave

import numpy as np

PIN = "cd6a88d9beb198eaedd1e46adff424537677ac2b"
TREE = "546521d63b6aa87cedd1cd9b8549c4a12d15df13"
SEEDS = (6370101, 6370102)
MODES = ("600S", "1200S", "2400S", "1200L")
LEAD = 24000
MARKER = "".join(f"{b:08b}"[::-1] for b in bytes.fromhex("d2a6a54d"))
def digest(b):
    return hashlib.sha256(b).hexdigest()

def verify_message(b):
    bits = "".join(f"{v:08b}"[::-1] for v in b)
    assert (bits + MARKER).find(MARKER) == len(bits)

def patch(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new, 1)

def build(src, out):
    s = src / "third_party/m110-modem"
    flags = ["g++", "-std=c++17", "-O2", "-pthread", "-I"+str(s), "-I"+str(s/"src")]
    for name in ("modem_rx", "modem_tx"):
        subprocess.run(flags+["-c", str(s/"api"/(name+".cpp")), "-o", str(out/(name+".o"))], check=True)
    objects = [str(out/(n+".o")) for n in ("modem_rx", "modem_tx")]
    main = s/"m110_lan/main.cpp"
    for path, name in [(s/"test/tx/modem_tx_wav.cpp", "tx"), (s/"m110a_rx/main.cpp","mf"), (main,"observed")]:
        subprocess.run(flags+[str(path)]+objects+["-o",str(out/name)], check=True)
    x = main.read_text()
    x = patch(x, '    void rx_tcp_data(uint8_t order, const uint8_t* data, size_t size) {',
              '    void rx_tcp_data(uint8_t order, const uint8_t* data, size_t size) {\n'
              '        std::fprintf(stderr,"L637WIRE id=%llu ord=%u len=%zu state=%d verdict=%d cut=%d\\n",\n'
              '          (unsigned long long)cur.id,unsigned(order),size,int(cur.st),int(cur.verdict),int(cur.cut));')
    x = patch(x, '        rx_tcp_verdict(cur.verdict);\n        rx = RxSt::NO_CARRIER;',
              '        std::fprintf(stderr,"L637CLOSE id=%llu bytes=%zu verdict=%d last=%d cut=%d\\n",\n'
              '          (unsigned long long)cur.id,cur.data.size(),int(cur.verdict),int(cur.last_sent),int(cur.cut));\n'
              '        rx_tcp_verdict(cur.verdict);\n        rx = RxSt::NO_CARRIER;')
    x = patch(x, '        if (!r->cut)\n            r->verdict = ok ? RxVerdict::ACCEPTED',
              '        std::fprintf(stderr,"L637HOST id=%llu ok=%d state=%d bytes=%zu cut=%d below=%d\\n",\n'
              '          (unsigned long long)id,int(ok),int(r->st),r->data.size(),int(r->cut),int(r->below_gate));\n'
              '        if (!r->cut)\n            r->verdict = ok ? RxVerdict::ACCEPTED')
    x = patch(x, '    std::fprintf(stderr, "observer end %llu %ld %d %d\\n",',
              '    std::fprintf(stderr,"L637NATIVE id=%llu seq=%d detected=%d ok=%d bytes=%zu prior_delivered=%zu cut=%d last=%d\\n",\n'
              '      (unsigned long long)j.id,int(r.eom_sequence),int(r.eom_detected),int(r.success),r.data.size(),delivered,int(cut),int(last_seen));\n'
              '    std::fprintf(stderr, "observer end %llu %ld %d %d\\n",')
    main_trace = out/"trace.cpp"
    main_trace.write_text(x)
    subprocess.run(flags+[str(main_trace)]+objects+["-o",str(out/"trace")], check=True)

def wav_read(path):
    with wave.open(str(path),"rb") as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate()) == (1,2,48000)
        return w.readframes(w.getnframes())

def wav_write(path, pcm):
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,48000,0,"NONE","not compressed"))
        w.writeframes(pcm)

def tx(out, mode, data, path):
    p = path.with_suffix(".bin")
    p.write_bytes(data)
    subprocess.run([str(out/"tx"),"--mode",mode,"--lead","0.5","--tail","1.0",str(p),str(path)],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return wav_read(path)

def mf(out, d, wav, R):
    iq = d/"iq.cf32"
    with iq.open("wb") as f:
        for b in R.iq_blocks(wav): f.write(b)
    with iq.open("rb") as f:
        p = subprocess.run([str(out/"mf"),"--format","cf32","--rate","96000","--offset","10000",
                            "--dial","0","--max-secs","180","-"],stdin=f,capture_output=True,text=True,timeout=120)
    (d/"mf.stdout").write_text(p.stdout);(d/"mf.stderr").write_text(p.stderr)
    h = re.findall(r"^msg=.*$",p.stdout,re.M)
    data = re.findall(r"^  hex=([0-9a-fA-F]*)$",p.stdout,re.M)
    assert len(data)==len(h)
    messages=[]
    for line, b in zip(h,data):
        fields=dict(re.findall(r"(?:^|\s)([a-z0-9_]+)=(\S+)",line))
        assert int(fields["bytes"]) == len(bytes.fromhex(b))
        messages.append(dict(data=b.lower(),accepted=fields["success"]=="1",complete=fields["eom"]=="1",
                             eom=fields["eom"]=="1",mode=fields["mode"],quality=fields["quality_db"]))
    counts=re.findall(r"(\d+) preamble\(s\) found, (\d+) decoded with success",p.stderr)
    assert len(counts)==1
    assert int(counts[0][1])==sum(m["accepted"] for m in messages) and p.returncode==int(not int(counts[0][1]))
    hsh=hashlib.sha256()
    with iq.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): hsh.update(b)
    return dict(messages=messages,acquired=int(counts[0][0]),iq_sha=hsh.hexdigest())

def ml(out, d, pcm, S, L, exe):
    d.mkdir()
    port=S._free_base()
    child=L.Modem(str(out/exe),port,str(d),rx_110d=False)
    dte=L.Dte(port)
    messages=[]; current=None; fed=threading.Event(); errors=[]
    start=None; last=time.monotonic(); producer=None
    clock=dict(samples=0,starved=0,stalls=0,max_wake_us=0,max_lag_us=0)
    def poll():
        nonlocal current,last
        assert child.p.poll() is None
        if select.select([dte.sock],[],[],0.05)[0]:
            for cmd,p in dte.read():
                if cmd not in (L.C_CARRIER,L.C_DATA_TRANSFER): continue
                last=time.monotonic()
                now=0 if start is None else (time.monotonic_ns()-start)//1000
                if cmd==L.C_CARRIER:
                    state,rate,bf=struct.unpack_from("!BII",p)
                    if state==1:
                        assert current is None
                        current=dict(data="",mode=L.mode_of(rate,bf)[0],chunks=[],packets=[],complete=False,
                                     eom=None,accepted=None,verdict=None,carrier_us=now)
                        messages.append(current)
                    elif current is not None:
                        current["close_us"]=now
                        current=None
                else:
                    assert current is not None and len(p)>=13
                    order,ident,b=p[0],bytes(p[1:13]),p[13:]
                    current["data"]+=b.hex()
                    current["packets"].append(ident.hex())
                    current["chunks"].append([len(b),order,now,clock["samples"]])
                    if order in (L.ORDER_FIRST_AND_LAST,L.ORDER_LAST):
                        current["complete"]=True
        dte.keepalive()
    def feed():
        try:
            data=pcm+bytes(2*96000)
            previous=start
            for i in range(0,len(data),960):
                b=data[i:i+960]; n=len(b)//2
                ideal=start+(clock["samples"]+n)*10**9//48000
                due=max(ideal,previous+n*10**9//48000-100000)
                ready=time.monotonic_ns()
                if ready<due: time.sleep((due-ready)/1e9)
                previous=time.monotonic_ns()
                wake=(previous-max(ready,due))//1000
                clock["starved"]+=int(wake>10000);clock["stalls"]+=int(ready>due+10000000)
                clock["max_wake_us"]=max(clock["max_wake_us"],wake)
                assert child.p.stdin.write(b)==len(b)
                child.p.stdin.flush()
                clock["samples"]+=n
                clock["max_lag_us"]=max(clock["max_lag_us"],(time.monotonic_ns()-ideal)//1000)
        except Exception as e: errors.append(repr(e))
        finally:
            try: child.p.stdin.close()
            except OSError as e: errors.append(repr(e))
            fed.set()
    try:
        deadline=time.monotonic()+20
        while not dte.up:
            assert time.monotonic()<deadline
            if dte.sock is None:
                try: dte.connect()
                except OSError:
                    dte.close();time.sleep(.2);continue
            poll()
        start=time.monotonic_ns();producer=threading.Thread(target=feed,daemon=True);producer.start()
        deadline=time.monotonic()+120+len(pcm)/96000
        while True:
            assert time.monotonic()<deadline
            poll()
            if fed.is_set():
                assert not errors,errors
                if current is None and time.monotonic()-last>=S.QUIET_S and b"input ended" in (d/"modem.log").read_bytes():
                    break
        for m in messages:
            if m["packets"]:
                v=child.result(bytes.fromhex(m["packets"][-1]))
                m.update(verdict=v[0],quality=v[1],accepted=None if v[0]==L.MISSING_VERDICT else v[0]=="accepted")
    finally:
        dte.close();child.stop()
        if producer: producer.join(2)
    log=(d/"modem.log").read_text(errors="replace")
    ends=[list(map(int,x)) for x in re.findall(r"^observer end (\d+) (\d+) (\d+) (\d+)$",log,re.M)]
    blocks=[list(map(int,x)) for x in re.findall(r"^observer block (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+)$",log,re.M)]
    reads=re.findall(r"^observer read (\d+)$",log,re.M)
    assert reads==[str(len(pcm)//2+96000)] and clock["samples"]==int(reads[0])
    forced=log.count("observer forced ");fallback=log.count("observer fallback ")
    drops=log.count("(dropped)")+log.count("burst dropped")+child.dropped_blocks
    if len(messages)==len(ends)==1 and not forced and not drops:
        messages[0]["eom"]=bool(ends[0][2])
    trace=[]
    for line in log.splitlines():
        if line.startswith("L637"):
            trace.append(dict(tag=line.split()[0],**{k:int(v) for k,v in (t.split("=") for t in line.split()[1:])}))
    return dict(messages=messages,ends=ends,blocks=blocks,forced=forced,fallback=fallback,drops=drops,
                clock=clock,trace=trace)

def identity(r):
    # Observer frame/push offsets are scheduling-sensitive; decoded block identities are not.
    return ([{k:v for k,v in m.items() if k not in ("carrier_us","close_us","packets","chunks")} |
             {"chunks":[x[:2] for x in m["chunks"]]} for m in r["messages"]],
            [[x[0],x[2],x[3]] for x in r["ends"]],
            [[x[0],x[1],*x[4:]] for x in r["blocks"]],r["forced"],r["fallback"],r["drops"])

def score(obj, truth):
    return [dict(length=len(b), exact=b==truth, overlap_errors=sum((v^w).bit_count() for v,w in zip(b,truth)),
                 missing=8*max(0,len(truth)-len(b)),extra=8*max(0,len(b)-len(truth)),
                 accepted=m.get("accepted"),complete=m.get("complete"),eom=m.get("eom"),mode=m.get("mode"))
            for m in obj["messages"] for b in [bytes.fromhex(m["data"])]]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();src=a.source.resolve();out=a.out.resolve()
    assert sys.byteorder=="little"
    def git(*args):return subprocess.check_output(["git","-C",str(src),*args],text=True).strip()
    assert git("rev-parse","HEAD")==PIN and git("rev-parse","HEAD:third_party/m110-modem")==TREE
    assert not git("status","--porcelain","--untracked-files=no")
    out.mkdir(parents=True,exist_ok=False)
    os.environ["OPENBLAS_NUM_THREADS"]="1"
    sys.path.insert(0,str(src/"conformance"))
    import runner_lib as R
    import stream_rx as S
    L=S._live("live_110a")
    build(src,out)
    def one(seed,mode,arm,pcm,truth,source_sha=None,cut_at=None):
        d=out/f"{seed}-{mode}-{arm}";d.mkdir()
        wav=d/"input.wav";wav_write(wav,pcm)
        f=mf(out,d,wav,R)
        n=ml(out,d/"native",pcm,S,L,"observed")
        t=ml(out,d/"trace",pcm,S,L,"trace")
        same=identity(n)==identity(t)
        row=dict(seed=seed,mode=mode,arm=arm,source_sha=source_sha,cut_at=cut_at,
                 pcm_sha=digest(pcm),payload_sha=digest(truth),frames=len(pcm)//2,
                 native_trace_identity=same,mf=f,ml=n,trace=t,
                 mf_score=score(f,truth),ml_score=score(n,truth))
        with (out/"records.jsonl").open("a") as log: log.write(json.dumps(row)+"\n")
        print(seed,mode,arm,"identity",same,"MF",row["mf_score"],"ML",row["ml_score"],
              "native/end/host",[r for r in t["trace"] if r["tag"] in ("L637NATIVE","L637HOST","L637CLOSE")],
              "fallback",n["forced"],n["fallback"],"drops",n["drops"],flush=True)
        assert same, (seed,mode,arm)
    for seed in SEEDS:
        for mode in MODES:
            payload=hashlib.shake_256(f"sindri-637/{seed}/{mode}".encode()).digest(512)
            verify_message(payload);verify_message(payload[:256])
            clean=tx(out,mode,payload,out/f"{seed}-{mode}-full.wav")
            short=tx(out,mode,payload[:256],out/f"{seed}-{mode}-short.wav")
            rate=int(mode[:-1]);frame=960 if rate==2400 else 800
            pre=9600*(3 if mode.endswith("S") else 24)
            half=512*8*48000//(2*rate*frame)*frame
            cut=LEAD+pre+half
            assert 0<half<512*8*48000/rate and 0<cut<len(clean)//2-48000
            clipped=clean[:2*cut]+bytes(len(clean)-2*cut)
            assert clipped[:2*cut]==clean[:2*cut] and len(clipped)==len(clean) and clipped!=clean
            for arm,pcm,truth in (("full",clean,payload),("cut",clipped,payload),("short",short,payload[:256])):
                one(seed,mode,arm,pcm,truth,digest(clean) if arm!="short" else digest(short),cut if arm=="cut" else None)
        rng=np.random.default_rng(seed^637)
        noise=bytes(2*480000) if seed==SEEDS[0] else np.clip(np.rint(rng.normal(0,700,480000)),-32768,32767).astype("<i2").tobytes()
        one(seed,"null","silence" if seed==SEEDS[0] else "noise",noise,b"")
if __name__=="__main__": main()
