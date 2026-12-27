#!/usr/bin/env python3
"""Offline actual native TX/RX coordinate/stage diagnostics; truth only after decisions."""
import argparse,array,cmath,json,math,os,random,re,statistics,subprocess
from pathlib import Path
from adverse629 import build,patch,generate,decode,bits,scan,MARK

DUMP=r'''
static void vec630(const char* tag,const std::vector<complex_t>& v) {
    const char* p=std::getenv("SINDRI_630_STAGE");
    if(!p)return;
    std::ofstream f(std::string(p)+"."+tag,std::ios::binary);
    for(size_t i=0;i<std::min<size_t>(v.size(),2880);++i){
      float a=v[i].real(),b=v[i].imag();
      f.write(reinterpret_cast<char*>(&a),4);f.write(reinterpret_cast<char*>(&b),4);
    }
}
'''
def prepare(s,o):
    build(s,o)
    # Preserve baseline executable; instrument disposable source only.
    h=s/'src/m110a/brain_decoder.h'
    x=patch(h.read_text(),'        grid.advance(filtered, true);\n        result.pre_data_symbols.clear();',
      '''        grid.advance(filtered, true);
        for(const auto& q:grid.steps()) std::fprintf(stderr,"L630FILESTEP frame=%ld shift=%ld rot=%.9g,%.9g\\n",q.frame,q.shift,q.rotation.real(),q.rotation.imag());
        result.pre_data_symbols.clear();''')
    h.write_text(x)
    p=o/'rxtrace.cpp';x=patch(p.read_text(),'class ModemRXImpl {',DUMP+'\nclass ModemRXImpl {')
    x=patch(x,'        std::vector<uint8_t> decoded = run_codec(equalized_symbols);',r'''
        if (mode_id==ModeId::M2400S) {
          std::fprintf(stderr,"L630ACQ file cut=%zu start=%d ds=%ld corr=%.9g mp=%d metric=%.9g phase=%.9g rate=%.9g freq=%.9g d1=%d d2=%d countdown=%d nativepo=%d\n",cut,brain_result.start_sample,decoder.data_start(brain_result),brain_result.correlation,brain_result.multipath,brain_result.mp_metric,brain_result.phase_offset,brain_result.phase_rate,brain_result.freq_offset_hz,brain_result.d1,brain_result.d2,brain_result.countdown,codec.probe_phase_offset(equalized_symbols));
          vec630("file_raw",brain_result.data_symbols);vec630("file_phase",phase_corrected);vec630("file_eq",equalized_symbols);
        }
        std::vector<uint8_t> decoded = run_codec(equalized_symbols);''')
    x=patch(x,'        const std::string other = S.cfg.mode == Mode::AUTO ? "" : preamble_contradicts(S.br, S.mode_id);',r'''
        if(S.mode_id==ModeId::M2400S){
          std::fprintf(stderr,"L630ACQ stream cut=%zu start=%d ds=%ld corr=%.9g mp=%d metric=%.9g phase=%.9g rate=%.9g freq=%.9g d1=%d d2=%d countdown=%d nativepo=%d\n",S.cut,S.br.start_sample,S.grid->data_start(),S.br.correlation,S.br.multipath,S.br.mp_metric,S.br.phase_offset,S.br.phase_rate,S.br.freq_offset_hz,S.br.d1,S.br.d2,S.br.countdown,S.phase_offset);
          for(const auto& q:S.grid->steps())std::fprintf(stderr,"L630STREAMSTEP frame=%ld shift=%ld rot=%.9g,%.9g\n",q.frame,q.shift,q.rotation.real(),q.rotation.imag());
          vec630("stream_raw",S.data);vec630("stream_phase",S.pcv());vec630("stream_eq",E);
        }
        const std::string other = S.cfg.mode == Mode::AUTO ? "" : preamble_contradicts(S.br, S.mode_id);''')
    p.write_text(x)
    f=['g++','-std=c++17','-O2','-pthread','-I'+str(s),'-I'+str(s/'src')]
    subprocess.run(f+[str(p),str(o/'htrace.cpp'),'-o',str(o/'trace')],check=True)
    tx=s/'api/modem_tx.cpp';t=patch(tx.read_text(),'#include <mutex>','#include <mutex>\n#include <fstream>\n#include <cstdlib>')
    t=patch(t,'class ModemTXImpl {',DUMP+'\nclass ModemTXImpl {')
    t=patch(t,'        stream.insert(stream.end(), symbols_with_probes.begin(), symbols_with_probes.end());',
      '''        vec630("tx",symbols_with_probes);
        stream.insert(stream.end(), symbols_with_probes.begin(), symbols_with_probes.end());''')
    (o/'txtrace.cpp').write_text(t)
    subprocess.run(f+[str(o/'txtrace.cpp'),str(s/'test/tx/modem_tx_wav.cpp'),'-o',str(o/'txtrace')],check=True)

def read(p):
    a=array.array('f');a.frombytes(p.read_bytes());assert len(a)%2==0
    return [complex(a[i],a[i+1]) for i in range(0,len(a),2)]
def corr(x,y):
    h=sum(a*b.conjugate() for a,b in zip(x,y))
    den=sum(abs(a)**2 for a in x)*sum(abs(b)**2 for b in y)
    return (abs(h)**2/den if den else 0),h
def anglewrong(x,y,rot=1):
    return abs(cmath.phase(x*rot*y.conjugate()))>math.pi/8
def stats(v,ref,po):
    assert len(v)==len(ref)==2880
    lag_results={}
    for lag in (-48,-2,-1,0,1,2,48):
        data=[];pilot=[]
        # Shift received relative to true using fixed offsets; no receiver selection.
        for f in range(60):
            a=48*f
            if a+lag<0 or a+47+lag>=len(v):continue
            data.append(corr(v[a+lag:a+lag+32],ref[a:a+32])[0])
            pilot.append(corr(v[a+32+lag:a+48+lag],ref[a+32:a+48])[0])
        lag_results[lag]=[statistics.median(data),statistics.median(pilot)]
    support=0;held_wrong=0;direct=0
    rot=cmath.exp(-1j*po*math.pi/4)
    for f in range(60):
        a=48*f
        q,h=corr(v[a+32:a+48],ref[a+32:a+48])
        direct+=sum(anglewrong(x,y,rot) for x,y in zip(v[a:a+32],ref[a:a+32]))
        if q>=.25 and abs(h)>0:
            support+=32;rr=h.conjugate()/abs(h)
            held_wrong+=sum(anglewrong(x,y,rr) for x,y in zip(v[a:a+32],ref[a:a+32]))
    return dict(lags=lag_results,held_support=support,held_wrong=held_wrong,direct_wrong=direct)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    o=a.out.resolve();o.mkdir(parents=True,exist_ok=False);prepare(a.source.resolve(),o)
    target=(b'DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 '*4)[:200]
    groups=[('target',173,target)]
    for seed in (6290102,6300101,6300102):
        r=random.Random(seed);p=bytes(r.randrange(256) for i in range(200));assert scan(bits(p)+MARK)==1600
        groups.append((str(seed),seed,p))
    with (o/'records.jsonl').open('x') as out:
        for name,seed,payload in groups:
            for lev in (None,8):
                tag=name+'-'+str(lev);work,clean,render=generate(o,'2400S',payload,tag,seed,lev)
                os.environ['SINDRI_630_STAGE']=str(work/'stage')
                subprocess.run([str(o/'txtrace'),'--mode','2400S','--lead','0.5','--tail','1.0',str(work/'payload'),str(work/'txcheck.wav')],check=True,capture_output=True)
                assert (work/'txcheck.wav').read_bytes()==(work/'clean.wav').read_bytes()
                chunk=480 if lev is None else 479
                plain=decode(o,work,payload,chunk,False);tr=decode(o,work,payload,chunk,True)
                assert all(tr[k]==plain[k] for k in plain)
                stage=work/'stage';ref=read(Path(str(stage)+'.tx'))
                log=(work/'trace.log').read_text().splitlines()
                acq=[l for l in log if l.startswith('L630ACQ ')]
                steps=[l for l in log if l.startswith(('L630FILESTEP','L630STREAMSTEP'))]
                assert len(acq)==2,acq
                if tag=='target-8':assert render=='506f9c7cdc4d4f78b7a8613c986e8febb729decce119e15e5c71da27ae96bae2'
                if tag=='6290102-8':assert render=='8d7f923ccf12caa46179a7f3fd871e04f9c6155880fbe48ca460471e341dde3d'
                if tag=='6290102-None':assert render=='dca43242a6a81db5b599241107a73f3ad7d5ee7ba55c2278e72146a92e1cbf27'
                r=dict(tag=tag,seed=seed,snr=lev,clean_sha256=clean,render_sha256=render,tx_identity=True,trace_identity=True,native=tr,acq=acq,steps=steps,stats={})
                for k,side in enumerate(('file','stream')):
                    po=int(re.search(r'nativepo=(-?\d+)',acq[k])[1]);assert po in (0,4)
                    for st in ('raw','phase','eq'):
                        v=read(Path(str(stage)+'.'+side+'_'+st))
                        r['stats'][side+'_'+st]=stats(v,ref,po)
                r['stage_identity']={st:Path(str(stage)+'.file_'+st).read_bytes()==Path(str(stage)+'.stream_'+st).read_bytes() for st in ('raw','phase','eq')}
                out.write(json.dumps(r)+'\n');out.flush()
                print(tag,acq,steps,tr['fields']['whole_exact'],tr['fields']['stream_exact'],r['stage_identity'],flush=True)
                for k,v in r['stats'].items():print(k,'lag0',v['lags'][0],'native',v['direct_wrong'],'held',v['held_wrong'],v['held_support'],'lags',v['lags'],flush=True)
if __name__=='__main__':main()
