# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc only. Locate hidden damage in consecutive blocks. Oracle
replacements are synthetic controls and never count as recovered frames."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from prepare530 import compile_probe
from trace529 import change, root, os, run, json, np, unpack
from gate530 import word, outcome, choose
from verify529 import metrics
from cache532 import observe
import map529,marker530,stop531

bank = Path('joint532')
parser = Path('oracle532')


def build():
    for dest,src in [(bank,stop531.dest),(parser,marker530.dest)]:
        if (dest/'probe').exists():
            continue
        dest.mkdir(mode=0o700)
        for d in ('channel','m110d'):
            copytree(src/d,dest/d)
        copyfile(src/'bench.cpp',dest/'bench.cpp')
        if dest==bank:
            h=dest/'m110d/appd_rx.h'
            h.write_text(change(h.read_text(),'        return path_delay;',
                    '        return path_delay ? path_delay : std::stoi(std::getenv("LAG532"));'))
        else:
            h=dest/'m110d/appd_walsh.h'
            s=change(h.read_text(),'                if(weak_block)std::abort();',
                     '                if(weak_block!=(std::getenv(("WEAK532_"+k).c_str())!=nullptr))std::abort();')
            h.write_text(change(s,'                    refined[j]=(replacement>>j)&1;',
                     '                    refined[j]=(replacement>>j)&1; if(weak_block)v[j]=refined[j];'))
        compile_probe(dest)


def case(seed):
    p=root/str(seed)
    t,order,noise,sha,[stock]=json.loads((p/'receiver').read_text())
    assert all(stock[:2]) and stock[2]==0 and sha==(p/'ready').read_text()
    env=dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    end=stock[4]
    ref=(p/'reference').read_text()
    bits=unpack(ref)
    assert len(bits)>=40*(end+1)
    def label(i):
        return word(bits[40*i:40*(i+1)])
    def data(i):
        v=np.fromfile(p/f'stock.{i}',count=127)
        return [word(r) for r in v[7:].astype(int).reshape(3,40)]
    previous=[i for i in range(end) if data(i)[2]!=label(i)]
    print(seed,'hidden errors',[(i,(data(i)[2]^label(i)).bit_count()) for i in previous],
          'stop',end,[(w^label(end)).bit_count() for w in data(end)[:2]],flush=True)
    if seed==5320602:
        g,words,scores,cost=observe(seed)
        loc=bank/str(seed)
        loc.mkdir(exist_ok=True)
        for arm,d in enumerate(map(int,g[0,[1,0]])):
            name=f'lag{d}'
            ok=loc/(name+'.ok')
            if not ok.exists():
                with patch.dict(os.environ,**env,LAG532=str(d),TRACE529=str(loc/name),BANK530=str(loc/name)):
                    digest,(_,_,[out]),_=run(t,order,p/'audio',True,bank/'probe')
                assert digest==sha and out[:5]==stock[:5]
                ok.write_text(sha)
            assert ok.read_text()==sha
            for i in [end-1,end]:
                with patch.object(map529,'root',bank):
                    z=map529.grid(seed,name,i)
                assert z.lag==d
                a,b,c=data(i)
                wide=np.fromfile(loc/f'{name}.wide.{i}').reshape(-1,2)
                old,fit,parent=map(int,wide[:3,0])
                assert old==b==c
                alt=a
                if i<end:
                    alt=int(np.fromfile(loc/f'{name}.native.{i}',count=4)[2])
                    assert words[1000*arm+i][:3]==[alt,old,parent]
                pick=choose(z,old,alt,fit,wide[2:10,0])
                truth=label(i)
                ranks=wide[2:,0].astype(int)
                def loss(w):
                    return (truth^int(w)).bit_count()
                print(d,i,'old alt parent fit full errors',list(map(loss,[old,alt,parent,fit,pick])),
                      'rank/count',np.flatnonzero(ranks==truth)+1,len(ranks),'nearest8',min(map(loss,ranks[:8])),
                      'truth vs full per mille',np.round(1000*(metrics(z,truth)-metrics(z,pick))[3:],3),flush=True)
    assert data(end)[0]!=data(end)[1]
    plans=[{}, {end:data(end)[1]}]
    if data(end)[1]!=label(end):
        plans.append({end:label(end)})
    if previous:
        fix={i:label(i) for i in previous}
        plans.extend([fix,{**fix,end:label(end)}])
    for edits in plans:
        extra={}
        for i,w in edits.items():
            extra[f'VERIFY530_{i}']=str(data(i)[2])
            extra[f'PATCH530_{i}']=str(w)
            if i==end:
                extra[f'WEAK532_{i}']='1'
        with patch.dict(os.environ,**env,**extra):
            digest,(_,_,[out]),logs=run(t,order,p/'audio',True,parser/'probe')
        assert digest==sha and out[:2]==stock[:2]
        assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(edits)
        if not edits:
            assert out[:5]==stock[:5] and out[-1]==stock[-1]
        print('oracle positions',sorted(edits),'stop source',
              ('off' if end not in edits else 'correct' if edits[end]==label(end) else 'refined'),
              'end and blocks',out[3:5],outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    build()
    for seed in [5320602,5320604,5320605,5320606]:
        case(seed)
