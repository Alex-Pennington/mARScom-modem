"""Compare stream acquisition, DFE input, taps and output before 150L sign choice."""
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
from votes646 import decode, require, patch, bits, scan, MARK
from ramp652 import PAIRS, TURN, CUT, variants
from check666 import measure

FRESH = (6790101, 6790102)
TAP = r"""
            if (trace679 && frame_ < 286) {
                if (data_step_!=4 || known_len_!=20 || probe_out.size()!=20) std::abort();
                std::fprintf(stderr,"F679 %d",frame_);
                for (const auto& taps : {dfe_.ff_taps(),dfe_.fb_taps()})
                    for (auto v:taps)
                        std::fprintf(stderr," %a %a",double(v.real()),double(v.imag()));
                for (int j=0;j<20;++j)
                    for (auto v:{probe_in[j],probe_out[j],probe_ref[j]})
                        std::fprintf(stderr," %a %a",double(v.real()),double(v.imag()));
                std::fprintf(stderr,"\n");
            }
"""
ACQ = r"""
        if (S.phase_offset < 0) {
            if (!S.dfe || S.pt || !S.have_gain || S.pre_data.empty()) std::abort();
            std::fprintf(stderr,"A679 %zu %d %d %a %a %d", S.sync.preamble_sample,
                int(S.br.d1),int(S.br.d2),double(S.br.freq_offset_hz),double(S.gain),int(S.br.multipath));
            for (const auto* list:{&S.br.preamble_symbols,&S.pre_data})
                for (auto v:*list) std::fprintf(stderr," %a %a",double(v.real()),double(v.imag()));
            std::fprintf(stderr,"\n");
        }
"""


def build(src, saved, out):
    out.mkdir()
    h = (src/'src/equalizer/frame_dfe.h').read_text()
    h = patch(h,'class FrameDfe {\npublic:', 'class FrameDfe {\npublic:\n    bool trace679=false;')
    h = patch(h,'            idx_ += pattern_len;',TAP+'            idx_ += pattern_len;')
    rx = patch((saved/'rx.cpp').read_text(),'#include "equalizer/frame_dfe.h"',h)
    for anchor, insert in [('            if (S.dfe) S.dfe->advance(',
                            '            if (S.dfe) S.dfe->trace679=true;\n'),
                           ('        if (S.phase_offset < 0) observe646(',ACQ)]:
        rx = patch(rx,anchor,insert+anchor)
    (out/'rx.cpp').write_text(rx)
    flags = ['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src')]
    drivers(src, saved, out)
    subprocess.run(flags+[out/'rx.cpp',saved/'h.cpp','-o',out/'trace'],check=True)
    subprocess.run(flags+[Path(__file__).with_name('horizon666.cpp'),'-o',out/'replay'],check=True)


def drivers(src, saved, out):
    # Skip the independent recording decode for stream-only observations.
    h = patch((saved/'h.cpp').read_text(),'        w = rx.decode(x);','')
    (out/'stream.cpp').write_text(h)
    flags = ['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src')]
    for receiver, name in [(out/'rx.cpp','stream'),(src/'api/modem_rx.cpp','baseline')]:
        subprocess.run(flags+[receiver,out/'stream.cpp','-o',out/name],check=True)


def stream_fields(row):
    return {k:v for k,v in row.items() if k.startswith(('stream_', 'blocks')) or
            k in ('err_stream','mode','sync_at','ended_early','input_s')}


def retained(out, original, label):
    d = out/label
    d.mkdir()
    path, = original.glob('audio.*')
    (d/'truth').write_bytes((original/'truth').read_bytes())
    both = label.startswith('6520101-')
    _,fields,blocks,seq,msgs = decode(out/('trace' if both else 'stream'),d,path,'observe')
    lines = (original/'plain.log').read_text().splitlines()
    summary, = [x for x in lines if x.startswith('file=')]
    old = dict(x.split('=',1) for x in summary.split() if not x.startswith('cpu_'))
    for s in (old,fields):
        s.pop('file')
    oldseq = [x.split()[1:] for x in lines if x.startswith('SEQ645 ')]
    names = ['observe.cat','eq.stream','observe.stream.bin']
    if both:
        names += ['eq.file','observe.whole.bin']
        require(fields==old and seq==oldseq,'recording drift')
    require(stream_fields(fields)==stream_fields(old) and len(seq)==len(oldseq)==2
            and seq[-1]==oldseq[-1] and blocks==[x for x in lines if x.startswith('  block ')],
            'stream drift')
    for name in names:
        require((original/name).read_bytes()==(d/name).read_bytes(), 'observer drift '+name)
    return d


def fresh(out, stock, seed):
    root = out/str(seed)
    root.mkdir()
    truth = bytearray(random.Random(seed).randbytes(300))
    truth[100:104] = bytes.fromhex('2d595ab2')
    require(scan(bits(truth)+MARK)==2400 and scan(bits(bytes(x^255 for x in truth)))==800,'marker')
    (root/'data').write_bytes(truth)
    subprocess.run([stock/'tx','--mode','150L','--lead','0.5','--tail','1.0',
                    root/'data',root/'head.wav'],check=True,capture_output=True)
    w = (root/'head.wav').read_bytes()
    x = np.frombuffer(w[44:],dtype='<i2')
    arms = dict(variants(x))
    for name in ('intact','dip1','turn1','turn8','step','back12','back36','back76'):
        if name.startswith('back'):
            end = TURN+800*int(name[4:])
            y = arms['step'].copy()
            y[end:] = x[end:]
        else:
            y = arms[name]
        d = root/name
        d.mkdir()
        path = d/'audio.wav'
        path.write_bytes(w[:44]+y.tobytes())
        (d/'truth').write_bytes(truth)
        base = decode(out/'baseline',d,path,'plain')
        traced = decode(out/'stream',d,path,'observe')
        require(base==traced and base[1]['blocks_same']=='1' and
                (d/'plain.cat').read_bytes()==(d/'observe.cat').read_bytes(),'stream parity')
        yield root/name


def capture(old, saved, out, pairs=PAIRS):
    for seed, _ in pairs:
        for arm in ('intact','step','dip1','turn1','quarter1','dip8','turn8'):
            root = saved/f'{seed}-{arm}'
            require((root/'full/audio.wav').read_bytes()[44:44+2*CUT]==
                    (root/'cut/audio.pcm').read_bytes(),'not a twin')
            for extent in ('full','cut'):
                yield retained(out,root/extent,f'{seed}-{arm}-{extent}')
    for seed in (6470101,6470102):
        for arm in ('early','return33','return151','return273','normal','unmarked'):
            yield retained(out,old/str(seed)/arm,f'{seed}-{arm}')
    for seed in FRESH:
        yield from fresh(out,saved/'stock',seed)


def inspect(d):
    lines = (d/'observe.log').read_text().splitlines()
    acq, = [x for x in lines if x.startswith('A679 ')]
    require(len(acq.split())==1031 and 'FALLBACK646' not in lines,'acquisition')
    frames = [x.split() for x in lines if x.startswith('F679 ')]
    require([int(x[1]) for x in frames]==list(range(286)),'frame inventory')
    samples = np.array([list(map(float.fromhex,x[2:])) for x in frames]).view(complex)
    taps = samples[:,:16]
    rx,eq,ref = samples[:,16:].reshape(286,20,3).transpose(2,0,1)
    symbols = np.fromfile(d/'eq.stream',dtype='<c8',count=288*40).reshape(288,40)
    require(np.array_equal(eq,symbols[:286,20:]),'probe alignment')
    def projection(x):
        return (x*ref.conj()).real.mean(axis=1)
    summary, = [x for x in lines if x.startswith('file=')]
    fields = dict(x.split('=',1) for x in summary.split())
    seq = [x.split() for x in lines if x.startswith('SEQ645 ')][-1]
    msg = (d/'observe.stream.bin').read_bytes()
    truth = (d/'truth').read_bytes()
    require((d/'observe.cat').read_bytes()==msg,'record concatenation')
    return (acq,taps,rx,symbols,projection(rx),projection(eq),
            int(fields['stream_ok']),int(seq[1]),len(msg),int(msg==truth),float(seq[5]))


def audit(out, dirs):
    rows = {}
    for d,(key,off,a,b,_) in zip(dirs,measure(out/'replay',dirs),strict=True):
        label = str(d.relative_to(out))
        acq,taps,rx,eq,u,v,ok,marker,n,exact,q = inspect(d)
        require(key==str(d) and label not in rows,'identity')
        rows[label] = acq,taps,rx,eq
        def first(mask):
            return int(np.argmax(mask)) if mask.any() else -1
        crossed = first(taps[:,5].real<0)
        negative = first(v<0)
        restored = first((np.arange(len(v))>negative)&(v>0)) if negative>=0 else -1
        print(label,off,a,b,ok,marker,n,exact,round(q,3),first(u<0),negative,restored,crossed)
    require(len(rows)==56,'incomplete')
    def equal(x,y,span):
        a,t,p,e = rows[x]
        b,s,q,f = rows[y]
        return (a==b and np.array_equal(t[:span],s[:span]) and
                np.array_equal(p[:span],q[:span]) and np.array_equal(e[:span],f[:span]))
    for seed,_ in PAIRS:
        for arm in ('intact','step','dip1','turn1','quarter1','dip8','turn8'):
            label = f'{seed}-{arm}-'
            require(equal(label+'full',label+'cut',286),'full/cut drift')
    for seed in FRESH:
        for end in (12,36,76):
            require(equal(f'{seed}/step',f'{seed}/back{end}',5),'early state drift')
    for seed in (6470101,6470102):
        for end in (33,151,273):
            require(equal(f'{seed}-early',f'{seed}-return{end}',5),'retained state drift')
    for seed in [x for x,_ in PAIRS]+list(FRESH):
        require(len({x[0] for key,x in rows.items() if key.startswith(str(seed))})==1,'acquisition drift')


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'platform')
    source, previous, saved, output = (Path(x).resolve() for x in sys.argv[1:])
    build(source,saved,output)
    audit(output,list(capture(previous,saved,output)))
