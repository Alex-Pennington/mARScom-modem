"""Reconstruct full clips independently and score the #100 binaries off-pool."""
from array import array
from hashlib import sha256
from pathlib import Path
import random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from check683 import read, require


def render(root,work,seed):
    data = random.Random(seed).randbytes(240)
    (work/'in').write_bytes(data)
    subprocess.run([root/'tx','--mode','150S','--lead','0.5','--tail','1.0','in','tx.wav'],
                   cwd=work,check=True,capture_output=True,timeout=60)
    with wave.open(str(work/'tx.wav'),'rb') as f:
        require((f.getframerate(),f.getsampwidth(),f.getnchannels())==(48000,2,1),'format')
        samples = array('h',f.readframes(f.getnframes()))
    require(len(samples)==792240 and sys.byteorder=='little','samples')
    rng = random.Random(9000000+seed)
    start = 24000+28800*8
    stop = start+28800
    for j in range(start,stop):
        samples[j] = min(32767,max(-32767,round(samples[j]+rng.gauss(0,32000))))
    return data,samples,start,stop


def receive(root,work,name,data,*,soft_sink=None):
    for key in ('whole','stream'):
        (work/('out.'+key+'.bin')).unlink(missing_ok=True)
    p = subprocess.run([root/name,'--chunk','480','--expect','in','--dump','out','rx.wav'],
                       cwd=work,capture_output=True,text=True,timeout=60)
    require(p.returncode in (0,1) and 'fallback=1' not in p.stdout,'native')
    if soft_sink is not None:
        soft_sink.extend([int(x) for x in l.split()[1:]]
                         for l in p.stderr.splitlines() if l.startswith('SOFT '))
    heads = [l for l in p.stdout.splitlines() if l.startswith(('cat_hash=','file='))]
    h = dict(re.findall(r'(\w+)=(\S+)',' '.join(heads)))
    early, = re.findall(r'^early=(\d+)',p.stdout,re.M)
    require(len(heads)==2 and early==h['blocks']=='22' and h['mode']=='3','header')
    require(all(h[k]=='1' for k in ('seq_s','seq_w','whole_eom','stream_eom')),'sequence')
    gates = [l.split()[1:] for l in p.stderr.splitlines() if l.startswith('GATE ')]
    flags = [int(v) for v in re.findall(r'^  block .*? pass=([01])',p.stdout,re.M)]
    raw = [bytes.fromhex(l[4:]) for l in p.stdout.splitlines() if l.startswith('raw=')]
    file,stream = [(work/('out.'+k+'.bin')).read_bytes() for k in ('whole','stream')]
    require(len(raw)==len(gates)==len(flags)==22 and len(file)==len(stream)==240
            and b''.join(raw)==stream and gates[-1][-1]=='1920','length')
    for j,(g,flag) in enumerate(zip(gates,flags,strict=True)):
        i,scored,span,minimum,q,floor,eom = map(float,g)
        require(i==j and flag==(span>=minimum and (not scored or q>=floor)),'gate')
    ok = int(h['stream_ok'])
    require(ok==int(h['ended_early'])==int(all(flags)),'completion')
    wrong = sum((a^b).bit_count() for a,b in zip(stream,data,strict=True))
    return (file,int(h['whole_ok'])),stream,ok,wrong,flags,gates


def verify(root,prior):
    old = {(r['seed'],r['task'].split('-')[-1],name):r['rows'][0][1]
           for i,r in enumerate(read(prior)) for name in [('rx','trial')[i%2]]}
    with TemporaryDirectory() as directory:
        work = Path(directory)
        for seed in (8300101,8300102,8310101,8310102):
            data,samples,start,stop = render(root,work,seed)
            for label,gain in [('clip',1),('scaled',.16)]:
                pcm = samples[:]
                pcm[start:stop] = array('h',(round(x*gain) for x in samples[start:stop]))
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                pair = []
                for name in ('rx','trial'):
                    file,bits,ok,wrong,flags,gates = receive(root,work,name,data)
                    if seed<8310000:
                        ref = old[seed,label,name]
                        require(ref['pcm']==sha256(pcm.tobytes()).hexdigest(),'pcm')
                        for path,(payload,accepted) in [('whole',file),('stream',(bits,ok))]:
                            x, = ref[path]
                            require(payload.hex()==x['hex'] and accepted==x['ok'],'identity')
                        require(flags==[int(b['pass']) for b in ref['blocks']],'pass flags')
                    if pair:
                        require(pair[0]==file,'file drift')
                    pair.append(file)
                    print(seed,label,name,ok,wrong,[j for j,v in enumerate(flags) if not v],
                          'gate7',*gates[7],flush=True)


if __name__=='__main__':
    verify(Path(sys.argv[1]).resolve(),sys.argv[2])
