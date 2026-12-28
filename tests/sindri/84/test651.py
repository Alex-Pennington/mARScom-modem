"""Require matched inputs, actual marker evidence and per-record integrity."""
import array
import json
from pathlib import Path
import subprocess
import sys

from native651 import SEEDS, TURN, CUT, require
from adverse629 import digest
from inversion642 import distance


def verify(root,log,reader):
    rows=list(map(json.loads,log.read_text().splitlines()))
    cases={(r['seed'],r['name']):r for r in rows}
    names=('intact','step','cut','onebit')
    require(len(cases)==len(rows)==8 and len({r['pcm'] for r in rows})==8,'inventory')
    for seed in SEEDS:
        d=root/str(seed)
        x=array.array('h',(d/'intact/audio.wav').read_bytes()[44:])
        y=array.array('h',(d/'step/audio.wav').read_bytes()[44:])
        require(len(x)==len(y) and x[:TURN]==y[:TURN] and
                all(a==-b for a,b in zip(x[TURN:],y[TURN:])), 'step')
        require((d/'cut/audio.pcm').read_bytes()==y[:CUT].tobytes(), 'cut')
        truth=(d/'intact/truth').read_bytes()
        require(distance(truth,(d/'onebit/truth').read_bytes())==1, 'paired bit')
        for name in names:
            r=cases[seed,name]
            path=d/name
            audio,=path.glob('audio.*')
            require(digest(audio.read_bytes())==r['pcm'], 'identity')
            require(r['same'] and not r['fallback'] and r['whole']==r['stream'], 'paths')
            msg=(path/'plain.whole.bin').read_bytes()
            require(msg==(path/'plain.stream.bin').read_bytes(), 'payload parity')
            side=r['stream']
            marker=int(name!='onebit')
            require(side['ok']==1 and side['seq']==side['eom']==marker, 'verdict')
            require(all(b[1] for b in r['blocks']) and
                    r['events']==[[0,0]]*(len(r['blocks'])-1)+[[1,marker]], 'records')
            if name=='intact':
                require(msg==truth and len(msg)==300, 'clean')
            elif name in ('step','cut'):
                require((path/'truth').read_bytes()==truth and len(msg)==178, 'length')
                require(distance(truth,msg)==1424 and not side['exact'], 'wrong prefix')
                require(len(r['blocks'])==2 and r['blocks'][0][2] and
                        r['blocks'][1][2]==(name=='step'), 'release')
            else:
                require(len(msg)==360 and side['errors']==2400, 'no-marker control')
            results=subprocess.check_output([reader,path],text=True).splitlines()
            a,b=[s.rsplit(' ',13)[1:] for s in results]
            require(int(a[0])==(0 if name=='intact' else 4), 'phase')
            if name in ('step','cut'):
                require((b[2],b[-1])==(('-1','absent') if name=='cut'
                                         else ('2400','positive')), 'alternate EOM')
                require(a[2:6]==['1424',str(side['errors']),'0','1120'] and
                        a[-1]=='positive', 'native false EOM and padding')
            print(seed,name,side['errors'],side['length'],round(side['q'],4),
                  a[2],a[-1],b[2],b[-1])


if __name__=='__main__':
    verify(*(Path(x).resolve() for x in sys.argv[1:]))
