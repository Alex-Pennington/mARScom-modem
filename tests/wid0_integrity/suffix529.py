# SPDX-License-Identifier: GPL-3.0-or-later
"""Source of evidence for uncovered blocks. Require the original receiver to
decode the entire suffix after one supported weak-block replacement."""
from trace529 import (root, Path, os, shutil, change, subprocess, run, targets,
                      TemporaryDirectory, json, np, unpack, sys, capture)
from map529 import read, scores, grid, word
from rescue528 import decide

dest = Path('suffix529')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d','channel'):
        shutil.copytree(root/folder,dest/folder)
    shutil.copyfile(root/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(h.read_text(),key,r'''
        if(weak_block && v!=refined && ip->input_bits==40 && pending.empty()
           && (pos-in.start_sym)/(nsym*kWalshLen)-1==std::stol(std::getenv("WEAK529"))){
            unsigned long long w=std::stoull(std::getenv("WORD529"));
            for(int j=0;j<40;j++)refined[j]=(w>>j)&1;
            std::fprintf(stderr,"one weak substitution\n");
        }else if (weak_block && v != refined) break;'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp',
                    '-o',dest/'probe'],check=True)


def propose(seed,rows,traces):
    stock = rows[0]
    if len(rows)!=4 or stock[2] or not all(stock[:2]):
        return None
    pool = decide(stock,rows[1:])
    if pool is stock or not pool[-1].startswith(stock[-1]):
        return None
    i = stock[4]
    path = root/str(seed)/f'stock.{i}'
    if i==0 or i*40!=len(stock[-1])*4 or pool[3]<40*(i+1) or not path.exists():
        return None
    meta = np.fromfile(path,count=127)
    first,refined,final = meta[7:].astype(int).reshape(3,40)
    if meta[5]>=.25 or np.array_equal(first,refined):
        return None
    assert np.array_equal(refined,final)
    z = grid(seed,'stock',i)
    candidate = traces['pooled'][2,40*i:40*i+40]
    winner = scores(z,candidate)
    for rival in (first,refined):
        if np.array_equal(candidate,rival):
            continue
        margin = winner-scores(z,rival)
        print('weak gain',i,z.lag,np.round(margin*1000,3))
        if min(margin)<=0:
            return None
    return i,word(candidate)


def test(seed):
    digest,rows,traces = read(seed)
    t,order,noise,_,_ = json.loads((root/str(seed)/'receiver').read_text())
    stock = rows[0]
    selected = stock
    proposal = propose(seed,rows,traces)
    if proposal:
        i,w = proposal
        os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                          WEAK529=str(i),WORD529=str(w))
        os.environ.pop('TRACE529',None)
        with TemporaryDirectory() as tmp:
            d,(_,_,[shadow]),logs = run(t,order,Path(tmp)/'audio',exe=dest/'probe')
        assert d==digest and logs.count('one weak substitution')==1
        pool = rows[1]
        print('shadow',shadow[:6], 'pooled',pool[:6])
        if shadow[:5]==pool[:5] and shadow[-1]==pool[-1]:
            selected = shadow
    truth = (root/str(seed)/'reference').read_text()

    def status(a):
        if not a[2]:
            return 'M'
        return 'E' if (all(a[:2]) and t[8]!='null' and a[3]==len(truth)*4
                       and a[-1]==truth) else 'W'
    print(seed,'raw',''.join(map(status,rows)), 'proposal',int(bool(proposal)),
          'decision',status(selected),flush=True)


def fresh():
    for j in range(4):
        t = [5282401,-3,75,20,1,0,450,2550,'dual','0']
        yield t,1,5290601+j,5282305 if j<2 else 5290701+j
    for j,mode in enumerate(['dual','dual','dual','single','null']):
        ch = 5290801+j
        sign = (-1)**j
        t = [ch,-3,75*sign,20*sign,[1,.5,2,1,1][j],[0,6,-6,0,0][j],
             [450,300,300,300,300][j],[2550,2700,2350,2350,2350][j],mode,'0']
        yield t,1,5290901+j,ch if mode=='null' else 5291001+j


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    if sys.argv[1]=='check':
        for _,_,seed,_ in targets():
            test(seed)
    elif sys.argv[1]=='fresh':
        for t,order,seed,noise in fresh():
            capture(t,order,seed,noise)
            test(seed)
    else:
        raise ValueError(sys.argv[1])

