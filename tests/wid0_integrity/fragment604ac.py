# SPDX-License-Identifier: GPL-3.0-or-later
"""Localize incomplete bytes on the frozen 604ab waveform pair."""
from hashlib import sha256
from unittest.mock import patch
from screen604ab import cases,args,Path,sys,subprocess,TemporaryDirectory
from truth603q import pack
import kit604ab as kit

TARGETS = ('low-29126423','high-29126423','low-29126421','low-29126424')


def instrument(f):
    k = '        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'
    kit.replace(f,k,r'''
        std::fprintf(stderr,"Quality %d %ld %.12g %d %d %d\n",
            int(flat604),pos,bq,alt_wins,r.blocks_decoded,int(!pending.empty()));
'''+k)
    k = '        // Deep fades can leave a valid Short block boundary'
    kit.replace(f,k,'        auto mid604=refined;\n'+k)
    k = '        if (weak_block && v != refined) break;'
    kit.replace(f,k,r'''
        if(ip->input_bits==40){
            std::fprintf(stderr,"Trace %d %ld %d",int(flat604),
                pos-nsym*kWalshLen,int(weak_block && v!=refined));
            for(const auto &word:{v,mid604,refined}){
                unsigned long long w=0;
                for(int i=0;i<40;i++) w|=uint64_t(word[i])<<i;
                std::fprintf(stderr," %llu",w);
            }
            std::fputc('\n',stderr);
        }
'''+k)


def build(exe,hook=instrument):
    original = kit.replace
    def edit(f,k,v):
        original(f,k,v)
        if f.name=='appd_walsh.h':
            with patch.object(kit,'replace',original):
                hook(f)
    with patch.object(kit,'replace',edit):
        kit.build(exe)


def replay(d,exe,row):
    wave = d/'wave'
    proc = subprocess.run([exe,*args(row),wave],check=True,text=True,
                          capture_output=True,timeout=180)
    truth,*lines = proc.stdout.splitlines()
    pair = []
    for i,line in enumerate(lines):
        fields = line.split()
        assert len(fields) in (9,10) and i==int(fields[0])
        pair.append((*map(int,fields[1:6]),fields[9] if len(fields)==10 else ''))
    assert len(pair)==2
    return (sha256(wave.read_bytes()).digest(),truth,pair),proc.stderr.splitlines()


def stages(truth,arm,i,log):
    q = [x.split()[2:] for x in log if x.startswith(f'Quality {i} ')]
    rows = [x.split()[2:] for x in log if x.startswith(f'Trace {i} ')]
    assert len(rows)>=arm[4] and len(rows)<=len(q)
    output = arm[-1]+('4b65a5b2' if arm[2] else '')
    ref = truth+'4b65a5b2'
    for j,(pos,stop,*words) in enumerate(rows):
        assert pos==q[j][0]
        if 10*(j+1)<=len(output):
            assert int(words[-1])==pack(output,j)
        if 10*(j+1)<=len(ref):
            bits = [(int(w)^pack(ref,j)).bit_count() for w in words]
            print(i,j,round(float(q[j][1]),6),q[j][2],stop,bits)
    if len(q)>len(rows):
        print(i,'early stop',q[-1][1:])


def report(d,targets=TARGETS):
    kit.build(d/'baseline')
    build(d/'trace')
    for name in targets:
        row = dict(cases())[name]
        control,_ = replay(d,d/'baseline',row)
        actual,log = replay(d,d/'trace',row)
        assert control==actual
        _,truth,pair = actual
        for i,arm in enumerate(pair):
            data = arm[-1]
            errors = sum((int(x,16)^int(y,16)).bit_count()
                         for x,y in zip(data,truth[:len(data)],strict=True))
            print(name,i,arm[:5],len(data)*4,errors,flush=True)
            stages(truth,arm,i,log)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
