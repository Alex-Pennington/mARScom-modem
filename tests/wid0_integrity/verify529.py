# SPDX-License-Identifier: GPL-3.0-or-later
"""One complete-block correction on a delivered SHORT message.
Both waveform checks must support it over both passes on all three grids."""
from copy import copy
from trace529 import (root, Path, os, shutil, change, subprocess, run, setup,
                      TemporaryDirectory, json, np, unpack, sys, source)
from map529 import read, grid, word
from audit525 import fit, validate, matrix
from bypass529 import bank, dest as banks, decode

dest = Path('verify529')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d','channel'):
        shutil.copytree(source/folder,dest/folder)
    shutil.copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(h.read_text(),key,r'''
        if(ip->input_bits==40 && (pos-in.start_sym)/(nsym*kWalshLen)-1==
                                  std::stol(std::getenv("BLOCK529"))){
            if(weak_block || v==refined)std::abort();
            auto old=std::stoull(std::getenv("BEFORE529"));
            auto after=std::stoull(std::getenv("AFTER529"));
            for(int j=0;j<40;j++){
                if(refined[j]!=int((old>>j)&1))std::abort();
                refined[j]=(after>>j)&1;
            }
            std::fprintf(stderr,"one correction\n");
        }
''' + key))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp',
                    '-o',dest/'probe'],check=True)


def metrics(z,w):
    x = matrix(z,w)
    prediction = []
    for j in range(3):
        q = copy(z)
        q.y = np.roll(z.y,1-j,axis=0)
        prediction.append(-validate(q,x,2).sum())
    return np.r_[fit(z,x),prediction]


def proposal(seed,stock,trace):
    if not all(stock[:3]) or stock[5] or stock[3]!=4*len(stock[-1]):
        return None
    diff = np.flatnonzero((trace[0]!=trace[1]).reshape(-1,40).any(axis=1))
    if len(diff)!=1 or 40*(diff[0]+1)>stock[3]:
        return None
    i = int(diff[0])
    delay,quality,alt = np.fromfile(root/str(seed)/f'stock.{i}',count=7)[[1,5,6]]
    if not delay or quality<.25 or (quality<.32 and alt):
        return None
    if not (banks/f'{seed}.ok').exists():
        bank(seed)
    assert (banks/f'{seed}.ok').read_text()==read(seed)[0]
    pairs = np.fromfile(banks/f'{seed}.{i}').reshape(-1,2)
    old,top = pairs[:2,0].astype(int)
    first = word(trace[0,40*i:40*i+40])
    assert old==word(trace[2,40*i:40*i+40])
    if top==old:
        return None
    z = grid(seed,'stock',i)
    winner = metrics(z,top)
    np.testing.assert_allclose(winner[:3].max(),pairs[1,1],rtol=0,atol=1e-10)
    for w in set([old,first])-{top}:
        advantage = winner-metrics(z,w)
        if not np.all(advantage>1e-10):
            return None
    return i,old,top


def test(seed):
    path = root/str(seed)
    t,order,noise,sha,rows = json.loads((path/'receiver').read_text())
    stock = rows[0]
    choice = proposal(seed,stock,read(seed)[2]['stock'])
    final = stock
    if choice is not None:
        i,old,top = choice
        os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                          BLOCK529=str(i),BEFORE529=str(old),AFTER529=str(top))
        with TemporaryDirectory() as tmp:
            digest,(_,_,[candidate]),logs = run(t,order,Path(tmp)/'audio',exe=dest/'probe')
        assert digest==sha and logs.count('one correction')==1
        expected = unpack(stock[-1])
        expected[40*i:40*i+40] = decode(top)
        if candidate[:5]==stock[:5] and candidate[-1]==np.packbits(expected).tobytes().hex():
            final = candidate
    ref = (path/'reference').read_text()

    def outcome(a):
        if not a[2]:
            return 'M'
        if t[8]=='null' or not all(a[:2]) or a[3]!=4*len(ref) or len(a[-1])!=len(ref):
            return 'W'
        return int((unpack(ref)^unpack(a[-1])).sum())
    print(seed,t[0],noise,sha[:16],t[8],int(choice is not None),outcome(stock),outcome(final),flush=True)


def stock_capture(t,order,seed,noise):
    path = root/str(seed)
    path.mkdir(mode=0o700)
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',TRACE529=str(path/'stock'))
    with TemporaryDirectory() as tmp:
        sha,(_,label,rows),_ = run(t,order,Path(tmp)/'audio',exe=root/'probe')
    os.environ.pop('TRACE529')
    (path/'reference').write_text(label)
    (path/'receiver').write_text(json.dumps([t,order,noise,sha,rows]))


def fresh():
    for j in range(6):
        t, order = setup(4700096) if j%2==0 else ([5282401,-3,75,20,1,0,450,2550,'dual','0'],1)
        t = [*t[:8],'dual','0']
        yield t,order,5291101+j,([4700096,5282305][j%2] if j<4 else 5291201+j)
    for j,mode in enumerate(['dual','dual','dual','single','null']):
        ch = 5291301+j
        sign = (-1)**j
        t = [ch,-3,75*sign,20*sign,[.5,1,2,1,1][j],[6,0,-6,0,0][j],
             [300,450,300,300,300][j],[2700,2550,2350,2700,2350][j],mode,'0']
        yield t,1,5291401+j,ch if mode=='null' else 5291501+j


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    if sys.argv[1]=='check':
        for seed in [5290101,5290102,5290103,5290602,5290603,5290604,4700096,5282803,4710427,5282205]:
            test(seed)
    elif sys.argv[1]=='fresh':
        for args in fresh():
            stock_capture(*args)
            test(args[2])
    else:
        raise ValueError(sys.argv[1])
