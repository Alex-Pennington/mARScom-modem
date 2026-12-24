# SPDX-License-Identifier: GPL-3.0-or-later
"""Log downstream decisions before permitting any pending-block replay."""
from pathlib import Path
from shutil import copytree,copyfile
from pair532 import solve,replay,root,np,patch,json,parser,os,word,outcome
from prepare530 import compile_probe
from trace529 import change,unpack
import pair532

dest=Path('suffix532')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(root/d,dest/d)
    copyfile(root/'bench.cpp',dest/'bench.cpp')
    h=dest/'m110d/appd_walsh.h'
    key='        if (weak_block && v != refined) break;'
    s=(parser/'m110d/appd_walsh.h').read_text()
    start=s.index('        if(ip->input_bits==40){\n            auto k=std::to_string')
    h.write_text(change(h.read_text(),key,s[start:s.index(key,start)]+key))
    compile_probe(dest)


def inspect(seed,opts):
    opts={k:(int(a),int(b),bool(c),int(d)) for k,(a,b,c,d) in opts.items()}
    path=dest/str(seed)
    path.mkdir(exist_ok=True)
    tag=path/'validated'
    p=root/str(seed)
    sha=(p/'ready').read_text()
    if not tag.exists():
        with patch.object(pair532,'parser',dest),patch.dict(os.environ,TRACE529=str(path/'resume')):
            out=replay(seed,opts)
        assert replay(seed,opts)==out
        tag.write_text(json.dumps([sha,opts,out]))
    h,old,out=json.loads(tag.read_text())
    assert h==sha and old==json.loads(json.dumps(opts))
    diffs=[]
    if out[2]:
        for j in range(out[4]):
            v=np.fromfile(path/f'resume.{j}',count=127)
            a,b,c=map(word,v[7:].astype(int).reshape(3,40))
            if j not in opts and len({a,b,c})!=1:
                diffs.append((j,round(float(v[5]),5),int(v[6]),a!=b,b!=c))
    return out,diffs


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed,ids,d in [(5310204,[3],None),(5310201,[1],None),(5320602,[5,6],-10),(5320606,[1],None)]:
        opts={j:solve(seed,j,d) for j in ids}
        out,diffs=inspect(seed,opts)
        ref=(root/str(seed)/'reference').read_text()
        print(seed,'outside disagreements',diffs,'outcome',outcome(out,ref,'dual'),flush=True)
