"""Isolate the step in an oracle window under otherwise identical gain."""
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
            for label,gain in [('clip',1),('scaled',.16)]:
                pcm = x[:]
                pcm[start:end] = array('h',(round(v*gain) for v in x[start:end]))
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                base = receive(root,work,'trial',data)
                file,bits,ok,wrong,flags,gates = receive(root,work,'step834',data)
                require(base[0]==file and base[1]==data and base[2]==(label=='scaled'),'831')
                require(gates[:6]==base[5][:6],'prefix')
                require(all((a[0],a[3],a[5])==(b[0],b[3],b[5])
                            for a,b in zip(gates,base[5],strict=True)),'threshold')
                print(seed,label,base[5][7][4],gates[7][4],ok,wrong,
                      [j for j,x in enumerate(flags) if not x],flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
