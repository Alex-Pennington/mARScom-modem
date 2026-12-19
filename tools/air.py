#!/usr/bin/env python3
"""File boundary to the authorized station. No device or keying operations."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import re
import resource
import subprocess
import tempfile
from time import monotonic

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import numpy as np
from scipy.io import wavfile
from scipy.signal import hilbert, resample_poly


def modes():
    for rate in (75,150,300,600,1200,2400,4800):
        for il in ('S' if rate==4800 else 'SL'):
            yield str(rate)+il, ('A',rate,il)
    for rate in (3200,4800,6400,8000,9600,12800):
        for il in (['US'] if rate==12800 else ['US','VS','S','M','L','VL']):
            yield 'C'+str(rate)+il, ('C',rate,il)
    for wid in range(14):
        for il in (['us'] if wid else [])+['s','m','l']:
            yield 'D'+str(wid)+il.upper(), ('D',wid,il)


MODES = dict(modes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(build,work,tool,*args):
    exe = build/('dsp' if tool.startswith('appc') else 'bM/bin')/tool
    proc = subprocess.run([exe,*map(str,args)],cwd=work,capture_output=True,
                          text=True,timeout=180)
    # The A receiver returns 1 for a valid capture with no successful decode.
    if not (tool=='m110a_rx' and proc.returncode==1):
        proc.check_returncode()
    return proc.stdout


def transmit(build,work,name,data):
    family,rate,il = MODES[name]
    (work/'in').write_bytes(data)
    if family=='A':
        run(build,work,'modem_tx_wav','--mode',name,'in','tx.wav')
    elif family=='C':
        run(build,work,'appc_tx','--mode',name[1:],'--out-rate',48000,'--in','in','--out','tx.wav')
    else:
        run(build,work,'m110d_tx','--wid',rate,'--il',il,'--superframes',3,
            '--rate',48000,'--in','in','-o','tx.wav')


def fields(text):
    return dict(line.split('=',1) for line in text.splitlines() if '=' in line)


def receive(build,work,name,capture):
    family,rate,il = MODES[name]
    mode = str(rate)+il
    fs,y = wavfile.read(capture)
    if fs not in (8000,16000,48000) or y.dtype!=np.int16 or y.ndim!=1 or not 0<len(y)<=fs*180:
        raise ValueError('expected up to 180 seconds of mono PCM16 at 8/16/48 kHz')
    if fs!=48000:
        y = np.clip(np.rint(resample_poly(y.astype(float),48000//fs,1)),-32768,32767).astype('<i2')
        fs = 48000
    if family=="A":
        z = resample_poly(hilbert(y.astype(float)/32768),2,1)
        z *= np.exp(2j*np.pi*10000*np.arange(len(z))/96000)
        z.astype('<c8').tofile(work/'rx.iq')
    else:
        wavfile.write(work/'rx.wav',fs,y)
    start = monotonic()
    if family=='A':
        text = run(build,work,'m110a_rx','--format','cf32','--rate',96000,'--offset',10000,'--dial',0,'rx.iq')
        heads = [line for line in text.splitlines() if line.startswith('msg=')]
        h = dict(re.findall(r'(\w+)="?([^"\s]+)',heads[0])) if len(heads)==1 else {}
        data = re.findall(r'^  hex=(.*)$',text,re.M)
        got = bytes.fromhex(data[0]) if len(data)==1 else b''
        sync = h.get('mode')==mode
        ok = h.get('success')==h.get('eom')=='1'
    elif family=='C':
        rows = list(map(json.loads,run(build,work,'appc_rx','--out-dir','.','rx.wav').splitlines()))
        hits = [r for r in rows if r['type']=='burst']
        files = list(work.glob('*.bin'))
        got = files[0].read_bytes() if len(files)==1 else b''
        sync = len(hits)==1 and hits[0]['mode']==mode
        ok = sync and hits[0]['eom']
    else:
        r = fields(run(build,work,'m110d_rx','rx.wav'))
        sync = (r.get('acquired')=='1' and r.get('wid_checksum')=='ok' and r.get('wid')==str(rate)
                and r.get('interleaver')==dict(us='ultra-short',s='short',m='medium',l='long')[il])
        got = re.sub(rb'\\x([0-9a-f]{2})',lambda m:bytes([int(m[1],16)]),r.get('text','').encode())
        ok = r.get('eom')=='1'
    return got,sync,ok,(monotonic()-start)/(len(y)/fs)


def errors(data,got):
    extra = abs(len(data)-len(got))
    return (sum(x!=y for x,y in zip(data,got))+extra,
            sum((x^y).bit_count() for x,y in zip(data,got))+8*extra)


def payload(plan,case):
    return random.Random(f"{plan['run']}/{plan['seed']}/{case['id']}").randbytes(64)


def save(path,obj):
    with path.open('x') as f:
        json.dump(obj,f,indent=2,allow_nan=False)
        f.write('\n')


def prepare(build,folder,tag,seed,names,rounds,window):
    if not names or len(names)!=len(set(names)) or not set(names)<=MODES.keys():
        raise ValueError('invalid mode list')
    if not re.fullmatch('[A-Za-z0-9_-]{1,48}',tag) or not 1<=rounds<=100 or not 1<=window<=86400:
        raise ValueError('invalid run, rounds or window')
    folder.mkdir()
    plan = dict(run=tag,seed=seed,rounds=rounds,window_s=window,cases=[])
    for n in range(rounds):
        for name in names:
            for direction in ('AB','BA'):
                key = f'{n+1:03}-{name}-{direction}'
                case = dict(id=key,mode=name,direction=direction)
                with tempfile.TemporaryDirectory() as tmp:
                    src = Path(tmp)/'tx.wav'
                    transmit(build,Path(tmp),name,payload(plan,case))
                    fs,x = wavfile.read(src)
                    target = folder/(key+'.wav')
                    target.write_bytes(src.read_bytes())
                    case.update(tx_sha256=digest(target),audio_s=len(x)/fs)
                plan['cases'].append(case)
    if sum(c['audio_s'] for c in plan['cases'])>window:
        raise ValueError('audio exceeds window, no valid plan issued')
    save(folder/'plan.json',plan)


def score(build,folder,rx,preflight=False):
    plan = json.loads((folder/'plan.json').read_text())
    fingerprint = digest(folder/'plan.json')
    expected = {c['id'] for c in plan['cases']}
    if not expected or len(expected)!=len(plan['cases']):
        raise ValueError('invalid plan')
    if not preflight:
        meta = json.loads((rx/'bench.json').read_text())
        if (meta['plan_sha256']!=fingerprint or meta['path']!='on-air'
                or not all(isinstance(meta[k],str) and meta[k].strip()
                           for k in ('A','B','conditions','station_log','utc_start'))
                or meta['A']==meta['B'] or not set(meta['bursts'])<=expected):
            raise ValueError('invalid station evidence')
    rows,groups,seen = [],{},set()
    stimuli = {c['tx_sha256'] for c in plan['cases']}
    end = 0
    for case in plan['cases']:
        key = case['id']
        name = case['mode']
        if name not in MODES or case['direction'] not in ('AB','BA') or not re.fullmatch(
                r'[0-9]{3}-'+name+'-'+case['direction'],key):
            raise ValueError('invalid case')
        tx = folder/(key+'.wav')
        if digest(tx)!=case['tx_sha256']:
            raise ValueError('changed stimulus')
        result = dict(id=key,status='missing')
        rows.append(result)
        g = groups.setdefault(name+'-'+case['direction'],dict(planned=0,scored=0,exact=0,
            lost=0,sync_failures=0,bit_errors=0,byte_errors=0,compared_bits=0,audio_s=0,max_rtf=0))
        g['planned'] += 1
        capture = tx if preflight else rx/(key+'.wav')
        if not preflight:
            record = meta['bursts'].get(key)
            if not record or not capture.is_file():
                continue
            start = record['offset_s']
            if type(start) not in (int,float) or not math.isfinite(start) or start<end:
                raise ValueError('invalid burst order or overlap')
            end = start+case['audio_s']
            if end>plan['window_s'] or record['tx_sha256']!=case['tx_sha256']:
                raise ValueError('outside window or wrong TX')
        sha = digest(capture)
        if not preflight and (sha in seen or sha in stimuli or sha!=record['rx_sha256']):
            raise ValueError('duplicate, loopback or changed recording')
        seen.add(sha)
        data = payload(plan,case)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                got,sync,ok,rtf = receive(build,Path(tmp),name,capture)
        except (ValueError,OSError,subprocess.SubprocessError) as exc:
            result.update(status='invalid',reason=str(exc)[:200])
            continue
        lost = not (sync and ok and len(data)==len(got))
        byte,bit = errors(data,got)
        status = 'lost' if lost else ('exact' if data==got else 'corrupt')
        result.update(status=status,rx_sha256=sha,bytes_rx=len(got),sync=sync,eom_ok=ok,
                      byte_errors=byte,bit_errors=bit,rtf=rtf)
        g['scored'] += 1
        g['lost'] += int(lost)
        g['sync_failures'] += int(not sync)
        g['exact'] += int(status=='exact')
        if not lost:
            g['bit_errors'] += bit
            g['byte_errors'] += byte
            g['compared_bits'] += 8*len(data)
        g['audio_s'] += case['audio_s']
        g['max_rtf'] = max(g['max_rtf'],rtf)
    for g in groups.values():
        g['ber'] = g['bit_errors']/g['compared_bits'] if g['compared_bits'] else None
        g['exact_bps'] = 512*g['exact']/g['audio_s'] if g['audio_s'] else None
    complete = all(g['scored']==g['planned'] for g in groups.values())
    return dict(run=plan['run'],plan_sha256=fingerprint,source='preflight' if preflight else 'bench-reported',
                evidence_sha256=None if preflight else digest(rx/'bench.json'),architecture=platform.machine(),
                driver_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                decoder_peak_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                complete=complete,passed=complete and all(x['status']=='exact' for x in rows),
                groups=groups,bursts=rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--build',type=Path,default=Path('build'))
    sub = p.add_subparsers(dest='cmd',required=True)
    new = sub.add_parser('prepare')
    new.add_argument('folder',type=Path)
    new.add_argument('--run',required=True)
    new.add_argument('--seed',type=int,default=39)
    new.add_argument('--modes',default='all')
    new.add_argument('--rounds',type=int,default=1)
    new.add_argument('--window',type=int,default=3600)
    log = sub.add_parser('log')
    log.add_argument('folder',type=Path)
    log.add_argument('rx',type=Path)
    for field in ('A','B','conditions','station-log','utc-start','offsets'):
        log.add_argument('--'+field,required=True)
    for cmd in ('preflight','score'):
        s = sub.add_parser(cmd)
        s.add_argument('folder',type=Path)
        if cmd=='score':
            s.add_argument('rx',type=Path)
        s.add_argument('output',type=Path)
    a = p.parse_args()
    if a.cmd=='prepare':
        prepare(a.build.resolve(),a.folder,a.run,a.seed,list(MODES) if a.modes=='all' else
                a.modes.split(','),a.rounds,a.window)
        print(digest(a.folder/'plan.json'))
        return 0
    if a.cmd=='log':
        plan = json.loads((a.folder/'plan.json').read_text())
        offsets = json.loads(Path(a.offsets).read_text())
        receipts = {}
        for c in plan['cases']:
            key = c['id']
            if key in offsets and re.fullmatch(r'[0-9]{3}-[A-Z0-9]+-(AB|BA)',key):
                receipts[key] = dict(offset_s=offsets[key],tx_sha256=digest(a.folder/(key+'.wav')),
                                     rx_sha256=digest(a.rx/(key+'.wav')))
        if set(offsets)!=set(receipts):
            raise ValueError('unknown burst')
        save(a.rx/'bench.json',dict(path='on-air',A=a.A,B=a.B,utc_start=a.utc_start,
             plan_sha256=digest(a.folder/'plan.json'),station_log=a.station_log,
             conditions=a.conditions,bursts=receipts))
        return 0
    report = score(a.build.resolve(),a.folder,getattr(a,'rx',None),a.cmd=='preflight')
    save(a.output,report)
    return 0 if report['passed'] else 1 if report['complete'] else 2


if __name__=='__main__':
    raise SystemExit(main())
