"""Read native PR86 soft/code/truth trace on 8 wrong accept targets and
8 distinct quality-matched exact cases. Two disjoint seed clusters pair
speech and no-interferer; fresh trace-off/on identity. No RX mutation.
Test whether fixed 64/128 coded-bit local discrepancy separates wrong
from exact before any gate proposal. Oracle truth used only for scoring."""
import argparse,json,os,re,struct,subprocess
from pathlib import Path
import numpy as np
from audit617 import audit,voice

COMMON=['--mode','75L','--bytes','450','--snr','10']
FRESH=(6170101,6170102)
KV=re.compile(r'(\w+)=("[^"]*"|\S+)')
def decode(exe,seed,voice_case,trace=None,voice_db=-25):
    cmd=[str(exe),*COMMON,'--seeds',f'{seed}:{seed}','-v']
    if voice_case:cmd+=['--voice',str(voice_db)]
    if trace:cmd+=['--trace',str(trace)]
    e={k:v for k,v in os.environ.items() if not k.startswith(('SINDRI_','M75_','M110_'))}
    r=subprocess.run(cmd,env=e,check=True,capture_output=True,text=True,timeout=90)
    row,=[x for x in r.stdout.splitlines() if x.startswith('seed=')]
    row={k:v.strip('"') for k,v in KV.findall(row)}
    return row,r.stdout,r.stderr

def metrics(file,seed,success):
    b=file.read_bytes()
    s,ok,n,nt=struct.unpack_from('<iiii',b)
    assert s==seed and ok==success and n>0 and nt>0 and len(b)==16+2*n+nt
    soft=np.frombuffer(b,dtype=np.int8,count=n,offset=16).astype(int)
    re=np.frombuffer(b,dtype=np.uint8,count=n,offset=16+n)
    truth=np.frombuffer(b,dtype=np.uint8,count=nt,offset=16+2*n)
    assert np.all(re<=1) and np.all(truth<=1)
    weight=np.abs(soft);hard=(soft<0)
    d=np.where(soft==0,.5,(hard!=re).astype(float))
    out={}
    for w in (64,128):
        assert n>=w
        v=np.ones(w)
        h=np.convolve(d,v,'valid')/w
        den=np.convolve(weight,v,'valid')
        e=np.convolve(weight*(hard!=re),v,'valid')/np.maximum(1,den)
        out[f'hard{w}']=float(h.max());out[f'weighted{w}']=float(e.max())
    # Truth scores kept separate: native chosen codeword is not truth.
    n0=min(n,nt);wrong=(re[:n0]!=truth[:n0]);bad=(hard[:n0]!=truth[:n0])
    out.update(coded=n,truth_bits=nt,chosen_code_errors=int(wrong.sum()),
               true_hard_errors=int((bad&(soft[:n0]!=0)).sum()),
               full_saturation=int((weight[:n0]==127).sum()),
               wrong_saturated=int((bad&(weight[:n0]==127)).sum()),
               wrong_codeword_saturated_support=int((wrong&(hard[:n0]==re[:n0])&(weight[:n0]==127)).sum()))
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True)
    ap.add_argument('--exe',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    records=audit(a.root)['voice_sir_m25'];paired=voice(records);by={x['seed']:x for x in records}
    with (out/'records.jsonl').open('x') as f:
        for i,(target,control) in enumerate(paired):
            for seed,kind in ((target,'wrong'),(control,'exact')):
                tr=out/f'{seed}.bin';row,_,log=decode(a.exe.resolve(),seed,True,tr)
                old=by[seed];keys=('seed','bits','err','success','eom','exact','sync','mode','quality_db','snr_db','foff','err_msg')
                matches=all(row[k]==str(old[k]) for k in keys)
                m=metrics(tr,seed,int(row['success']))
                r=dict(pair=i,kind=kind,seed=seed,record_match=matches,reported=row,metrics=m)
                f.write(json.dumps(r)+'\n');f.flush()
                print('TRACE',seed,kind,matches,row['err'],row['success'],m,flush=True)
        for seed in FRESH:
            for speech in (True,False):
                tr=out/f'{seed}-{speech}.bin';row,stdout,stderr=decode(a.exe.resolve(),seed,speech,tr)
                row0,stdout0,stderr0=decode(a.exe.resolve(),seed,speech)
                assert row==row0 and stdout==stdout0 and stderr==stderr0
                m=metrics(tr,seed,int(row['success']))
                r=dict(kind='fresh_speech' if speech else 'fresh_clean',seed=seed,trace_match=True,reported=row,metrics=m)
                f.write(json.dumps(r)+'\n');f.flush()
                print('FRESH',seed,speech,row['err'],row['success'],m,flush=True)
if __name__=='__main__':main()
