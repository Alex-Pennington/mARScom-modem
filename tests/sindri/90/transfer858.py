"""Apply the sign-only attribution test to all 720 repeats of a known block."""
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import wave

from terms852 import changes, decode, require, receive
from swap855 import combine, unpack
from verify831 import render

ANCHORS = {8350101:(6,.863672,-.163537,.574855,.965405),
           8350102:(9,.823734,-.106525,.579172,.929518)}


def trace(root,work,data,name):
    path = work/'terms852.txt'
    path.unlink(missing_ok=True)
    history = []
    file,stream,ok,wrong,flags,gates = receive(root,work,name,data,soft_sink=history)
    raw = list(map(int,path.read_text().split()[2:]))
    u = sum(history[:22],[])
    require(len(raw)==720 and combine(raw)==history[7] and decode(u)[:1920]==unpack(stream),'binding')
    return file,raw,u,ok,wrong,float(gates[7][4])


def run(root):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for seed,(count,a,b,c,d) in ANCHORS.items():
            data,original,lo,hi = render(root,work,seed)
            truth = unpack(data)
            for level,q,r in [(1,a,b),(.16,c,d)]:
                pcm = original[:]
                pcm[lo:hi] = array('h',(round(x*level) for x in pcm[lo:hi]))
                with wave.open(str(work/'rx.wav'),'wb') as f:
                    f.setparams((1,2,48000,0,'NONE','NONE'))
                    f.writeframes(pcm.tobytes())
                file,x,u,ok,old,s = trace(root,work,data,'modem_rx852')
                other,y,v,passed,new,t = trace(root,work,data,'trial852')
                require(file==other and max(abs(q-s),abs(r-t))<1e-5 and ok and
                        old==(0 if level==1 else count) and passed==(level!=1) and not new,'835')
                def errors(raw):
                    return changes(decode(u[:1260]+combine(raw)+u[1440:])[:1920],truth)
                before = errors(x)
                z = [-i if i*j<0 else i for i,j in zip(x,y,strict=True)]
                after = errors(z)
                print(seed,level,'opposed',len(changes(x,z)),'before',len(before),
                      'after',len(after),'new',len(after-before),'both',len(errors(y)),
                      'gain gate',passed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve())
