# SPDX-License-Identifier: GPL-3.0-or-later
"""Restore a missing marker only when both passes agreed through it and
one native recovery changed its block. Synthetic, byte-aligned SHORT only."""
from trace529 import Path, np, os, shutil, subprocess, source, setup, change, run, marker
from trace529 import TemporaryDirectory, unpack, targets, sys
from guard528 import previous

dest = Path('rollback529')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        shutil.copytree(source/d,dest/d)
    src = 'inline bool rollback529;\n'+(source/'bench.cpp').read_text()
    src = change(src,"use_predict=*arm!='0';","rollback529=*arm=='5'; use_predict=false;")
    (dest/'bench.cpp').write_text(src)
    h = dest/'m110d/appd_walsh.h'
    s = h.read_text()
    key = '        // Deep fades can leave a valid Short block boundary'
    s = change(s,key,'        const auto before529=refined;\n'+key)
    key = '        if (weak_block && v != refined) break;'
    s = change(s,key,r'''
        if(ip->input_bits==40){
            auto pack529=[](const auto& bits){
                unsigned long long x=0;
                for(int j=0;j<40;j++)x=2*x+bits[(j+34)%40];
                return x;
            };
            std::fprintf(stderr,"passes %lld %lld %lld\n",
                         (long long)pack529(v),(long long)pack529(before529),
                         (long long)pack529(refined));
            if(rollback529)refined=before529;
        }
''' + key)
    h.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}','-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp','-o',dest/'probe'],check=True)


def inspect(stock, logs):
    if not all(stock[:2]) or stock[2] or not stock[6]:
        return None
    words = [list(map(int,s.split()[1:])) for s in logs if s.startswith('passes ')][:stock[4]]
    if not words:
        return None
    data = np.array(words,dtype=np.int64).T
    first, refined, final = [b''.join(int(x).to_bytes(5,'big') for x in a) for a in data]
    assert len(words)==stock[4] and final.hex()==stock[-1]
    # Simulate the native bit-by-bit marker search, including unaligned hits.
    bits = np.unpackbits(np.frombuffer(refined,dtype=np.uint8))
    hits = np.flatnonzero((np.lib.stride_tricks.sliding_window_view(bits,32)==marker).all(axis=1))
    if not len(hits):
        return None
    end = int(hits[0])
    if end<=0 or end%8:
        return None
    count = (end+32+39)//40
    changed = np.flatnonzero(data[1,:count]!=data[2,:count])
    if len(changed)!=1 or changed[0]<end//40:
        return None
    assert refined[:5*(end//40)]==final[:5*(end//40)]
    if first[:5*count]!=refined[:5*count]:
        return None
    return end,refined[:end//8].hex(),count


def trial(t, order, seed, noise, expected=''):
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'audio'
        sha,(_,truth,[stock]),logs = run([*t[:-1],'0'],order,path,exe=dest/'probe')
        assert sha.startswith(expected)
        proposal = inspect(stock,logs)
        out = stock
        if proposal:
            end,payload,count = proposal
            digest,(_,_,[shadow]),_ = run([*t[:-1],'5'],order,path,True,dest/'probe')
            assert sha==digest
            if shadow[:5]==[1,1,1,end,count] and shadow[-1]==payload:
                out = shadow

    def status(row):
        if not row[2]:
            return 'M'
        if t[8]=='null' or not all(row[:2]) or row[3]!=len(truth)*4 or row[-1]!=truth:
            return 'W'
        return 'E'
    assert out is stock or not stock[2]
    print(seed,t[0],noise,t[8],sha[:16],stock[4:7],int(proposal is not None),
          status(stock)+status(out),out[3],flush=True)


def cases(group):
    if group=='check':
        for line in previous.splitlines():
            seed,prefix = line.split()
            seed = int(seed)
            yield *setup(seed),seed,seed,prefix
        yield *setup(4700096),5282803,5282903,'737b341e3189b2b8'
        yield *list(targets())[-1],'2d7f4154d2e8bcad'
    elif group=='fresh':
        for j in range(6):
            t,order = setup(4700096 if j%2==0 else 4710427)
            yield t,order,5290101+j,t[0] if j<4 else 5290201+j
        for j,mode in enumerate(['dual','dual','dual','dual','single','null']):
            ch = 5290301+j
            sign = (-1)**j
            t = [ch,-3,75*sign,20*sign,[.5,1,2,2,1,1][j],[6,0,-6,6,0,0][j],
                 300 if j!=1 else 450,[2700,2550,2350,2700,2350,2350][j],mode,'0']
            yield t,1,5290401+j,ch if mode=='null' else 5290501+j
    else:
        raise ValueError(group)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for args in cases(sys.argv[1]):
        trial(*args)
