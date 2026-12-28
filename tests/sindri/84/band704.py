"""150L paired pre-receiver bandpass. Stream only. No decoder switches."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from timing698 import FIR, STEP, require, decode
from distance703 import bits, MARK, scan, table


def render(wav,jj,amplitude,filtered):
    x = np.frombuffer(wav[44:],dtype='<i2').astype(float)
    for j in jj:
        start = STEP+20*j-10
        x[start:start+20] *= 0 if amplitude else -1
    if filtered:
        x = np.convolve(x,FIR,mode='same')
    y = np.rint(.5*x)
    require(y.min()>=-32768 and y.max()<32768,'clip')
    return wav[:44]+y.astype('<i2').tobytes()


def run(stock,tools,reader,out):
    out.mkdir()
    mapping = table(reader)
    for seed,t in ((7040101,2),(7040102,102)):
        root = out/str(seed)
        root.mkdir()
        truth = random.Random(seed).randbytes(300)
        require(scan(bits(truth)+MARK)==2400 and scan(bits(bytes(x^255 for x in truth)))==-1,'payload')
        (root/'payload').write_bytes(truth)
        subprocess.run([stock/'tx','--mode','150L','--lead','0.5','--tail','1.0',
                        root/'payload',root/'src.wav'],check=True,capture_output=True)
        wav = (root/'src.wav').read_bytes()
        for name,n in [('raw',0),('raw',6),('band',0),('band',4),('band',5),('band',6),('mute',6)]:
            d = root/f'{name}{n}'
            d.mkdir()
            audio = d/'audio.wav'
            audio.write_bytes(render(wav,mapping[t][:4*n],name=='mute',name!='raw'))
            (d/'truth').write_bytes(truth)
            r = decode(tools/'baseline',d,audio,'plain')
            obs = decode(tools/'stream',d,audio,'observe')
            require(r==obs and (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'parity')
            _,fields,blocks,seq,msgs = r
            wrong = sum((a^b).bit_count() for a,b in zip(msgs[1],truth))
            print(seed,t,d.name,fields['stream_ok'],len(msgs[1]),wrong,fields['stream_eom'],
                  fields['stream_bqmin'],fields['stream_q'],flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
