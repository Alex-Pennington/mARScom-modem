# SPDX-License-Identifier: GPL-3.0-or-later
"""Only if stock identifies WID 0 and has no EOM, require three matching decodes.
Agreement under different weightings is correlated. Count raw wrong deliveries."""
from tempfile import TemporaryDirectory
from scipy.signal import welch
from front528 import weight, lead, os, run, Path, baseline, np, unpack, sys
from capture525 import setup
from blind528 import change, shutil, subprocess

dest = Path('rescue528')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d','channel'):
        shutil.copytree(baseline/folder,dest/folder)
    shutil.copyfile(baseline/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    s = change(h.read_text(),key,r'''
        std::fprintf(stderr,"quality %d %.7f %d %d %d\n",
            int((pos-in.start_sym)/(nsym*kWalshLen))-1,bq,alt_wins,int(v!=refined),recovery_delay);
''' + key)
    h.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp',
                    '-o',dest/'probe'],check=True)


def powers(x):
    yield lead(x)
    for start in [256,896]:
        f, p = welch(x[start:start+640], fs=9600,nperseg=256,noverlap=128,detrend=False)
        yield np.interp(np.fft.rfftfreq(len(x),1/9600),f,p)


def decide(stock, rows):
    if not all(stock[:2]) or stock[2] or len(rows)!=3:
        return stock
    a = rows[0]
    if (all(a[:3]) and a[3]>0 and a[3]==len(a[-1])*4 and
            all(b[:5]==a[:5] and b[-1]==a[-1] for b in rows[1:])):
        return a
    return stock


def trial(t,order,seed,noise):
    t = [*t[:-1],'0']
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    rows = []
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'input'
        sha, (_, ref, [stock]), logs = run(t,order,path,exe=dest/'probe')
        print('case',seed,t[0],noise,t[8],sha[:16],flush=True)

        def trace(row, logs):
            q = [x.split()[1:] for x in logs if x.startswith('quality ')]
            print('lock',row[:6],'weak or near', [a for a in q if float(a[1])<.32],flush=True)

        trace(stock,logs)
        if all(stock[:2]) and not stock[2]:
            x = np.fromfile(path,dtype=np.float64)
            for p in powers(x):
                weight(x,p).tofile(path)
                _, (_, _, [out]), logs = run(t,order,path,True,dest/'probe')
                rows.append(out)
                trace(out,logs)
    final = decide(stock,rows)

    def status(row):
        if not row[2]:
            return 'M'
        if not row[1] or t[8]=='null' or row[3]!=len(ref)*4 or len(row[-1])!=len(ref):
            return 'W'
        return int((unpack(row[-1])^unpack(ref)).sum())
    print('result',seed,status(stock),[status(a) for a in rows],status(final),flush=True)


def cases(group):
    if group=='check':
        yield [5282401,-3,75,20,1,0,450,2550,'dual','0'],1,5282205,5282305
        for s in (4700083,4700096,4701004,4710427):
            yield *setup(s),s,s
    elif group=='fresh':
        for j,mode in enumerate(['dual','dual','dual','dual','single','null']):
            ch = 5282401 if j<2 else 5282501+j
            sign = -1 if j in (3,4) else 1
            yield [ch,-3,75*sign,20*sign,1,0,450,2550,mode,'0'],1,5282601+j,ch if mode=='null' else 5282701+j
    else:
        raise ValueError(group)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for args in cases(sys.argv[1]):
        trial(*args)
