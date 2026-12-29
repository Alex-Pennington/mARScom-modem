"""Compare whole and streaming 300S before and after traceback. Temporary build only."""
from collections import defaultdict
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import wave

import length783


def trace(key,expr):
    return ('\n{ std::fprintf(stderr,"T784 '+key+'"); for(auto sample784 : '+expr+
            ') std::fprintf(stderr," %d",int(sample784)); std::fprintf(stderr,"\\n"); }\n')


def edit(path,changes):
    s=path.read_text()
    for key,extra in changes:
        if s.count(key)!=1:
            raise ValueError(key)
        s=s.replace(key,key+extra)
    path.write_text(s)


def observe(root):
    src=root/'third_party/m110-modem'
    edit(src/'src/modem/m110a_codec.h',[
        ('size_t coded_per_block = 0;',trace('file_soft','soft_bits')),
        ('ViterbiDecoder viterbi;\n            viterbi.decode_block(soft_for_viterbi, decoded_bits, true);',
         trace('file_in','soft_for_viterbi')+trace('file_done','decoded_bits'))])
    edit(src/'src/modem/viterbi.h',[('if (flush) {\n            auto remaining = flush_decoder();',trace('file_pre','output'))])
    edit(src/'api/modem_rx.cpp',[
        ('const auto v = S.codec->block_viterbi_input(soft);',
         trace('stream_soft','soft')+trace('stream_in','v')),
        ('S.blocks_fed++;',trace('stream_pre','S.bits')),
        ('std::vector<uint8_t> decoded = M110ACodec::bits_to_bytes(fbits);',
         trace('stream_done','fbits')),
        ('void stream_fallback() {',' std::abort();')])
    subprocess.run(['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-I.','-Isrc',
                    '-D_USE_MATH_DEFINES','api/modem_rx.cpp','test/rx/stream_vs_whole.cpp',
                    '-o',root/'observer'],cwd=src,check=True)


def capture(root,seed,signals,shift=187200,sigma=900):
    truth=random.Random(seed).randbytes(240)
    (root/'in').write_bytes(truth)
    subprocess.run([root/'tx','--mode','300S','--lead','0.5','--tail','1.0','in','tx.wav'],
                   check=True,cwd=root,capture_output=True)
    with wave.open(str(root/'tx.wav'),'rb') as f:
        assert f.getparams()[:4]==(1,2,48000,446640)
        clean=f.readframes(f.getnframes())
    for label,pcm in signals(clean,SimpleNamespace(seed=seed,sigma=sigma,shift=shift)):
        with wave.open(str(root/'rx.wav'),'wb') as f:
            f.setparams((1,2,48000,0,'NONE','NONE'))
            f.writeframes(pcm)
        for exe in ('rx','observer'):
            for k in ('whole','stream'):
                (root/f'out.{k}.bin').unlink(missing_ok=True)
            p=subprocess.run([root/exe,'--chunk','480','--expect','in','--dump','out','rx.wav'],
                             cwd=root,capture_output=True,text=True,timeout=60)
            assert p.returncode in (0,1)
            stdout=[s for s in p.stdout.split() if not s.startswith('cpu_')]
            pair=[(root/f'out.{k}.bin').read_bytes() for k in ('whole','stream')]
            if exe=='rx':
                native=stdout,pair,p.returncode
            else:
                assert native==(stdout,pair,p.returncode)
        h=dict(t.split('=',1) for t in stdout if '=' in t)
        assert h['mode']=='5' and h['blocks_same']=='1'
        d=defaultdict(list)
        for line in p.stderr.splitlines():
            if line.startswith('T784 '):
                _,key,*v=line.split()
                d[key].append(list(map(int,v)))
        yield label,truth,pair,h,d


def diff(a,b):
    z=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    return (len(z),z[0] if z else -1)


def unpack(payload):
    return [(v>>j)&1 for v in payload for j in range(8)]


def compare(core,pair,h,d):
    assert len(d['file_pre'])==len(d['file_done'])==len(d['file_in'])==len(d['file_soft'])
    u=d['file_in'][-1]
    v=sum(d['stream_in'],[])
    x=d['file_soft'][-1]
    y=sum(d['stream_soft'],[])
    a,b=d['file_pre'][-1],d['stream_pre'][-1]
    f=d['file_done'][-1]
    g=d['stream_done'][-1] if d['stream_done'] else b
    assert len(u)>=4320 and len(v)>=4320 and len(x)==2*len(u) and len(y)==2*len(v)
    assert core.decode(u)==a and core.decode(v)==b
    assert a==f[:len(a)] and f[:len(pair[0])*8]==unpack(pair[0])
    assert g[:len(pair[1])*8]==unpack(pair[1])
    assert g[:2126]==b[:2126]
    for key,seq in [('whole',f),('stream',g)]:
        assert int(h[key+'_eom'])==int(core.marker(seq)==1920)
    fields=[len(d['file_pre']),len(u)//360,len(v)//360]
    for left,right,n in [(x,y,720),(u,v,360),(a,b,180)]:
        fields.extend([diff(left[:12*n],right[:12*n]),
                       diff(left[10*n:11*n],right[10*n:11*n])[0],
                       diff(left[11*n:12*n],right[11*n:12*n])[0]])
    for left,right,n in [(x,y,720),(u,v,360)]:
        l,r=left[10*n:11*n],right[10*n:11*n]
        fields.append((sum(i*j<0 for i,j in zip(l,r)),sum(abs(i)==127 for i in l),
                       sum(abs(i)==127 for i in r),l.count(0),r.count(0)))
    return fields+[list(map(core.marker,[a,f,b,g])),len(d['stream_done']),
                   diff(a[1920:1952],b[1920:1952])[0]]


def main(repo,cluster,root):
    length783.build(repo,cluster,root)
    observe(root)
    sys.path.insert(0,str(root))
    import core
    for seed in (7830101,7830102):
        for label,truth,pair,h,d in capture(root,seed,core.signals):
            print(seed,label,h['stream_ok'],*compare(core,pair,h,d),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),Path(tmp))
