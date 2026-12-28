"""Paired 150L neighbors with complementary disturbance masks."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from band704 import bits, MARK, scan, table, require, FIR, STEP, decode


def run(stock,tools,reader,out):
    out.mkdir()
    masks = table(reader)
    for seed,t in ((7050101,2),(7050102,102)):
        root = out/str(seed)
        root.mkdir()
        for twin in (0,1):
            truth = bytearray(random.Random(seed).randbytes(300))
            truth[t//8] ^= twin<<(t%8)
            require(scan(bits(truth)+MARK)==2400 and scan(bits(bytes(x^255 for x in truth)))==-1,'payload')
            tx = root/str(twin)
            tx.mkdir()
            (tx/'payload').write_bytes(truth)
            subprocess.run([stock/'tx','--mode','150L','--lead','0.5','--tail','1.0',
                            tx/'payload',tx/'src.wav'],capture_output=True,check=True)
            wav = (tx/'src.wav').read_bytes()
            jj = masks[t][24:] if twin else masks[t][:24]
            for width in (0,20,32):
                d = tx/str(width)
                d.mkdir()
                x = np.frombuffer(wav[44:],dtype='<i2').astype(float)
                for j in jj:
                    center = STEP+20*j
                    x[center-width//2:center+width//2] *= -1
                y = np.rint(.5*np.convolve(x,FIR,mode='same'))
                require(y.min()>=-32768 and y.max()<32768,'range')
                audio = d/'audio.wav'
                audio.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                a = decode(tools/'baseline',d,audio,'plain')
                b = decode(tools/'stream',d,audio,'observe')
                require(a==b and (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'parity')
                row = table(reader,d)[t]
                print(seed,t,twin,width,a[1]['stream_ok'],len(a[-1][1]),a[-1][1]==truth,*row,flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
