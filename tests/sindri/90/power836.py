"""Observe a fixed 2x power-rise test before the trial's gain is applied."""
from array import array
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

from half835 import SEEDS
from verify831 import render, receive, require


def run(root):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        path = work/'power836.txt'
        for seed in SEEDS:
            data,x,start,end = render(root,work,seed)
            with wave.open(str(work/'tx.wav'),'rb') as f:
                clean = array('h',f.readframes(f.getnframes()))
            for name,pcm in [('intact',clean),('clip',x),('scaled',x[:])]:
                if name=='scaled':
                    pcm[start:end] = array('h',(round(v*.16) for v in x[start:end]))
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                path.unlink(missing_ok=True)
                ref = receive(root,work,'trial',data)
                require(ref==receive(root,work,'power836',data),'parity')
                power = {}
                for line in path.read_text().splitlines():
                    f,v = line.split()
                    # The DFE waits for lookahead, so a complete frame may be
                    # observable twice. Use only the first available value.
                    power.setdefault(int(f),float(v))
                require(sorted(power)==list(range(216,288)) and min(power.values())>0,'frames')
                ratios = [36*power[j]/sum(power[t] for t in range(j-36,j))
                          for j in range(252,288)]
                hits = [i for i,r in enumerate(ratios) if r>=2]
                print(seed,name,*ratios[:2],max(ratios),hits,ref[2],ref[3],flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
