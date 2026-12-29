"""Independent tail condition on selected 150S Playback inputs. No tuning."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from play903 import sources, decode
from half1025 import build

PREFIX = {8080114: '5c946823d34272d8', 10030101: '89155745cc9d1608',
          10030102: '8cba855e460e3ce8'}


def check(root,d,trial):
    for seed,expected in PREFIX.items():
        for kind,truth,iq in sources(root,d,seed):
            if kind=='noise':
                assert sha256(iq).hexdigest().startswith(expected)
            signal = iq+bytes(3*96000*8)
            a,x,u,_ = decode(root/'rx',d,signal,truth)
            b,y,v,_ = decode(trial,d,signal,truth)
            def window(f):
                return f['start_s'],f['end_s']
            print(seed,kind,window(a),window(b),len(u),len(v),x==y,flush=True)
            if seed==8080114:
                assert u==([658,660] if kind=='noise' else [])
            assert window(a)==window(b)
            assert kind!='intact' or not u
            assert not v or (u and x==y), 'new or changed wrong'


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root = Path(sys.argv[1]).resolve()
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        check(root,d,build(root,d))
