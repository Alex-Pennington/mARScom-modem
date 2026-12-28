"""Offline I16. Pace synthetic PCM through loopback only. No radio or external feed."""
import json
from pathlib import Path
import random
import select
import socket
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
import wave

from survey654 import require, sha256

SEEDS = (6780101,6780102)
ARMS = ('cut','short','legacy','full')
FS = 48000
STOP = 24000+28800+180*8*40


def ports():
    for base in range(31410,31570,3):
        reserved = []
        try:
            for i,kind in enumerate((socket.SOCK_STREAM,socket.SOCK_STREAM,socket.SOCK_DGRAM)):
                s = socket.socket(socket.AF_INET,kind)
                reserved.append(s)
                s.bind(('127.0.0.1',base+i))
            return base
        except OSError:
            pass
        finally:
            for s in reserved:
                s.close()
    raise RuntimeError('loopback ports busy')


def generate(c,d,data,legacy):
    (d/'in').write_bytes(data)
    subprocess.run([c/('noend' if legacy else 'modem_tx_wav'),'--mode','1200S',
                    '--lead','0.5','--tail','1.0','in','tx.wav'],cwd=d,
                   check=True,capture_output=True)
    with wave.open(str(d/'tx.wav'),'rb') as w:
        require(w.getparams()[:3]==(1,2,FS),'format')
        return w.readframes(w.getnframes())


def trial(L,c,d,raw):
    port = ports()
    child = L.Modem(str(c/'m110_lan'),port,str(d),rx_110d=False)
    client = L.Dte(port)
    ring = L.Ring(seconds=30)
    frames = 0
    on = off = None
    chunks = []
    data = bytearray()
    try:
        until = time.monotonic()+10
        while not client.up:
            require(time.monotonic()<until and child.p.poll() is None,'startup')
            if not client.sock:
                try:
                    client.connect()
                except OSError:
                    time.sleep(.05)
                    continue
            if select.select([client.sock],[],[],.05)[0]:
                client.read()
        start = time.monotonic()
        worst = 0
        for i in range(0,len(raw),960):
            part = raw[i:i+960]
            due = start+(frames+len(part)//2)/FS
            while True:
                wait = due-time.monotonic()
                if wait<=0 or not select.select([client.sock],[],[],wait)[0]:
                    break
                for cmd,p in client.read():
                    if cmd==L.C_CARRIER:
                        state,rate,bf = struct.unpack_from('!BII',p)
                        if state==1:
                            require(on is None and (rate,bf)==(1200,720),'carrier')
                            on = frames
                        elif on is not None:
                            require(off is None,'duplicate close')
                            off = frames
                    elif cmd==L.C_DATA_TRANSFER:
                        require(on is not None and off is None and len(p)>=13,'transfer')
                        last_id = p[1:13]
                        chunks.append([p[0],len(p)-13])
                        data.extend(p[13:])
            worst = max(worst,time.monotonic()-due)
            child.feed(part)
            ring.write(frames,part)
            frames += len(part)//2
            client.keepalive()
        require(child.p.poll() is None and not child.dropped_blocks and
                not client.ps.drops and chunks and off is not None,'incomplete capture')
        verdict = child.result(last_id)[0]
    finally:
        client.close()
        child.stop()

    # Apply live_110a.check_burst bounds at the measured fed_ext timestamps.
    lo = on-int((720/1200+L.CHECK_LEAD_S)*FS)
    tail = int(L.CHECK_TAIL_S*FS)
    require(0<=lo<off and off+tail<=frames and ring.span()==(0,frames),'coverage')
    ctx = SimpleNamespace(ring=ring,conf={'bin-dir':str(c)},work=str(d/'work'))
    def score(a,b):
        rec = L.Checker.check(ctx,dict(e0=a,e1=b,mode='1200S',data=bytes(data)))
        require(rec.get('exit')==0,str(rec.get('why')))
        return [rec['verdict'],rec.get('verified_bytes'),rec.get('tail')]
    return dict(pcm=sha256(raw).hexdigest(),frames=frames,on=on,off=off,
                window=[lo,off+tail],late_ms=round(1000*worst,2),chunks=chunks,
                last=any(o in (L.ORDER_LAST,L.ORDER_FIRST_AND_LAST) for o,n in chunks),
                modem=verdict,n=len(data),digest=sha256(data).hexdigest(),
                live=score(lo,off),full=score(0,frames-tail))


def run(c,logs):
    logs.mkdir()
    sys.path.insert(0,str(c/'tools'))
    import live_110a as L
    require(L.RATE==FS and L.CHECK_RATE==8000,'rates')
    for i,seed in enumerate(SEEDS,1):
        truth = random.Random(seed).randbytes(360)
        with TemporaryDirectory() as folder:
            d = Path(folder)
            full = generate(c,d,truth,False)
            for arm in ARMS:
                wav = (full[:2*STOP]+bytes(len(full)-2*STOP) if arm=='cut' else
                       full if arm=='full' else generate(c,d,truth[:180],arm=='legacy'))
                raw = bytes(2*3*FS)+wav+bytes(2*3*FS)
                r = trial(L,c,d,raw)
                (logs/str(i)).write_bytes((d/'modem.log').read_bytes())
                print(json.dumps(dict(seed=seed,arm=arm,**r)),flush=True)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
