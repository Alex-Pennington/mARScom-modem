"""Test the loss boundary with fixed clip shape and a quantization control."""
from array import array
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from verify831 import render, receive, require


def run(root):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for seed in (8300101,8300102,8310101,8310102):
            data,x,start,end = render(root,work,seed)
            for label,gain in [('half',.5),('threequarters',.75),('restore',None)]:
                y = x[:]
                if gain is None:
                    values = [max(-32767,min(32767,round(round(v*.16)/.16))) for v in x[start:end]]
                    require(max(abs(a-b) for a,b in zip(values,x[start:end],strict=True))<=4,'rounding')
                else:
                    values = [round(v*gain) for v in x[start:end]]
                y[start:end] = array('h',values)
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(y.tobytes())
                old = None
                for name in ('rx','trial'):
                    file,bits,ok,wrong,flags,gates = receive(root,work,name,data)
                    require(old is None or file==old,'paired file')
                    old = file
                    failed = [j for j,v in enumerate(flags) if not v]
                    print(seed,label,name,ok,wrong,failed,gates[7][4],int(file[0]==data),file[1],flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
