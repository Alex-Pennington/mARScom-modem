"""Trace native 150L streaming and file signs on the frozen 646 pairs."""
import array
import json
import os
from pathlib import Path
import random
import subprocess
import sys

from adverse629 import MARK, bits, digest, patch, scan
from inversion642 import distance, require
from step645 import STEP, build as stock_build

SEEDS = (6460101, 6460102)
FRAMES = (0.5, 2, 10, 26, 36, 300)
TRACE = r'''
static void observe646(const char* side, const std::vector<complex_t>& x) {
    if (x.size()<29*40) std::abort();
    M110ACodec probe(ModeId::M150L);
    std::fprintf(stderr,"SIGN646 %s %zu",side,x.size());
    for (int f:{0,8,16,24}) {
        auto first=x.begin()+40*f;
        std::vector<complex_t> w(first,first+200);
        int a=probe.probe_phase_offset(w);
        for(auto& v:w) v=-v;
        std::fprintf(stderr," %d/%d",a,probe.probe_phase_offset(w));
    }
    std::fprintf(stderr,"\n");
    std::ofstream out(std::string(std::getenv("CAP646"))+side,std::ios::binary);
    out.write(reinterpret_cast<const char*>(x.data()),x.size()*sizeof(complex_t));
}
'''


def build(src, out, stock):
    if not stock.exists():
        stock.mkdir()
        stock_build(src,stock)
    flags=['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src')]
    rx=(src/'api/modem_rx.cpp').read_text()
    a='class ModemRXImpl {'
    rx=patch(rx,a,TRACE+a)
    a='        std::vector<uint8_t> decoded = run_codec(equalized_symbols);'
    rx=patch(rx,a,'        observe646("file",equalized_symbols);\n'+a)
    a='        if (S.phase_offset < 0) S.phase_offset = S.codec->probe_phase_offset(E);'
    rx=patch(rx,a,'        if (S.phase_offset < 0) observe646("stream",E);\n'+a)
    a='    void stream_fallback() {'
    rx=patch(rx,a,a+'\n        std::fprintf(stderr,"FALLBACK646\\n");')
    h=(stock/'test.cpp').read_text()
    a='    DecodeResult s = rx.finish();'
    h=patch(h,a,'    fprintf(stderr,"FINISH646 %zu\\n",blocks.size());\n'+a)
    a='    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;'
    h=patch(h,a,r'''
    std::ofstream(dump+".cat",std::ios::binary).write(reinterpret_cast<char*>(cat.data()),cat.size());
'''+a)
    a='        fed = i + n;'
    h=patch(h,a,a+r'''
        if (i==0 || blocks.empty()) fprintf(stderr,"FED646 %zu\n",fed);
''')
    (out/'rx.cpp').write_text(rx)
    (out/'h.cpp').write_text(h)
    subprocess.run(flags+[str(out/'rx.cpp'),str(out/'h.cpp'),'-o',str(out/'trace')],check=True)
    t=(src/'test/tx/modem_tx_wav.cpp').read_text()
    (out/'legacy.cpp').write_text(patch(t,'    cfg.mode = m->second;',
                                     '    cfg.mode = m->second;\n    cfg.include_eom = false;'))
    subprocess.run(flags+[str(src/'api/modem_tx.cpp'),str(out/'legacy.cpp'),
                          '-o',str(out/'legacy')],check=True)


def cases(out, stock, seed):
    root=out/str(seed)
    root.mkdir()
    payload=random.Random(seed).randbytes(200)
    require(scan(bits(payload)+MARK)==1600, 'embedded marker')
    for name, tx, data in [('clean',stock/'tx',payload),('legacy',out/'legacy',payload[:179])]:
        (root/name).write_bytes(data)
        wav=root/(name+'.wav')
        subprocess.run([str(tx),'--mode','150L','--lead','0.5','--tail','1.0',
                        str(root/name),str(wav)],check=True,capture_output=True)
    wav=(root/'clean.wav').read_bytes()
    x=array.array('h',wav[44:])
    require(wav[36:40]==b'data' and min(x)>-32768,'PCM')
    yield 'clean',wav,payload
    yield 'legacy',(root/'legacy.wav').read_bytes(),payload[:179]
    for f in (None,*FRAMES):
        j=0 if f is None else STEP+int(800*f)
        require(j<len(x),'transition')
        y=x[:j]+array.array('h',(-a for a in x[j:]))
        yield 'negative' if f is None else 'f'+str(f),wav[:44]+y.tobytes(),payload
    # Native reader also accepts a headerless signed little-endian PCM file.
    yield 'cut',x[:STEP+576*800].tobytes(),payload
    rng=random.Random(seed+1000)
    sigma=7000*(8/10**(-1.75/10))**0.5
    y=array.array('h',(max(-32768,min(32767,round(a+rng.gauss(0,sigma)))) for a in x))
    yield 'noise',wav[:44]+y.tobytes(),payload


def decode(binary, d, path, label):
    r=subprocess.run([str(binary),'--expect',str(d/'truth'),'--dump',str(d/label),
                      '--chunk','480',str(path)],env=dict(os.environ,CAP646=str(d/'eq.')),
                     capture_output=True,text=True,timeout=180)
    require(r.returncode in (0,1),'decoder')
    (d/(label+'.log')).write_text(r.stdout+r.stderr)
    summary,=[l for l in r.stdout.splitlines() if l.startswith('file=')]
    fields=dict(x.split('=',1) for x in summary.split() if not x.startswith('cpu_'))
    blocks=[l for l in r.stdout.splitlines() if l.startswith('  block ')]
    seq=[l.split()[1:] for l in r.stderr.splitlines() if l.startswith('SEQ645 ')]
    msgs=[(d/(label+'.'+s+'.bin')).read_bytes() for s in ('whole','stream')]
    return r.returncode,fields,blocks,seq,msgs


def score(out,stock,seed,name,pcm,truth):
    d=out/str(seed)/name.replace('clean','normal').replace('legacy','unmarked')
    d.mkdir()
    path=d/('audio.pcm' if name=='cut' else 'audio.wav')
    path.write_bytes(pcm)
    (d/'truth').write_bytes(truth)
    native=decode(stock/'rx',d,path,'plain')
    require(native==decode(out/'trace',d,path,'observe'), 'observer changed result')
    _,fields,blocks,seq,msgs=native
    log=(d/'observe.log').read_text().splitlines()
    fed=0
    signs={}
    for line in log:
        if line.startswith('FED646 '):
            fed=int(line.split()[1])
        if line.startswith('SIGN646 '):
            _,side,n,*votes=line.split()
            signs[side]=[int(n),votes]
            if side=='stream':
                signs['by']=(fed+480)/48000
        if line.startswith('FINISH646 '):
            before=int(line.split()[1])
    fallback='FALLBACK646' in log
    require(fallback or 'stream' in signs,'missing sign')
    records=[]
    cat=(d/'observe.cat').read_bytes()
    i=0
    for k,line in enumerate(blocks):
        b=dict(x.split('=',1) for x in line.split()[2:])
        j=i+int(b['bytes'])
        records.append([float(b['at']),int(b['pass']),k<before,i,j,
                        distance(cat[i:j],truth[i:j]),max(0,j-max(i,len(truth)))])
        i=j
    require(i==len(cat) and len(seq)==2,'coverage')
    if before and not fallback:
        require(signs['by']<=records[0][0]+.00051,'late trace')
    row=dict(seed=seed,name=name,pcm=digest(pcm),signs=signs,fallback=fallback,
             blocks=records,same=cat==msgs[1])
    for k,side in enumerate(('whole','stream')):
        msg=msgs[k]
        row[side]=dict(ok=int(fields[side+'_ok']),seq=int(seq[k][0]),q=float(seq[k][4]),
                       length=len(msg),errors=distance(msg,truth),exact=msg==truth,
                       padded=msg==truth+bytes(1))
    return row


def panel(out,stock):
    for seed in SEEDS:
        for case in cases(out,stock,seed):
            print(json.dumps(score(out,stock,seed,*case)),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__,'little endian with assertions')
    src,out,stock=(Path(s).resolve() for s in sys.argv[1:])
    out.mkdir(exist_ok=False)
    build(src,out,stock)
    panel(out,stock)
