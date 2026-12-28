# SPDX-License-Identifier: GPL-3.0-or-later
"""R05: actual WID0 pre-word gate on verified 632 residual, disjoint fresh controls."""
import argparse,json,os,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import carry595 as c
import boundary587 as b
import local622 as p
import tone632 as t

PIN='6bac8a90f66ceb6035023f95cac16c25505a1010'
OLD={'base':'d11e1dba6bb63d13e0077a3db7d53fd289b0347c9d3a9409f93f61165be0e639',
     'clean':'38bdb275e72e48883e5c272b84f7926478d0eb016402412cab1ea6fcd71192cf',
     'target':'ad2d3004b3d203363b186aae049f97926e651da32456e91382d2c72780c86de1',
     'offtime':'84112492d5fd75cf1df1f4aa964d3a77e0619a9f181b326504421eedccf08e78'}
PANEL=((6320101,-12,10.25,.70,False),(6360101,-12,11.25,.70,True),(6360102,-13,14.75,.75,True))

def build(root,o):
    c.build(root,o)
    src=o/'source'; f=src/'m110d/appd_rx.h';s=f.read_text()
    def patch(old,new):
        nonlocal s
        s=b.once(s,old,new)
    patch('        if (!acquire_and_read(r)) return r;',
r'''        const bool entered636=acquire_and_read(r);
        if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636ENTRY ok=%d acquired=%d wid=%d check=%d wave=%d inter=%d K=%d counts=%zu metric=%.17g start=%.17g data_sym=%ld shape=%s\n",
            int(entered636),int(r.acquired),r.wid.raw,int(r.wid.checksum_ok),r.wid.waveform,r.wid.interleaver,r.wid.constraint,r.counts.size(),r.acq_metric,r.preamble_start_sample,data_start_sym_,r.preamble_shape.c_str());
        if (!entered636) return r;''')
    patch('        if (!acquire(r, nine, single)) return false;',
r'''        const bool acquired636=acquire(r,nine,single);
        if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636LOCK ok=%d nine=%.17g nt=%ld nf=%.17g single=%.17g st=%ld sf=%.17g\n",
            int(acquired636),nine.metric,nine.t,nine.f,single.metric,single.t,single.f);
        if (!acquired636) return false;''')
    patch('        return read_preamble(r) && r.wid.checksum_ok;',
r'''        const bool read636=read_preamble(r);
        if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636CHECK refine=%d read=%d check=%d raw=%d count_n=%zu shape=%s data_sym=%ld\n",
            int(refine_frequency),int(read636),int(r.wid.checksum_ok),r.wid.raw,r.counts.size(),r.preamble_shape.c_str(),data_start_sym_);
        return read636 && r.wid.checksum_ok;''')
    patch('            if (read_preamble(rt, true) && rt.wid.checksum_ok && rt.wid.waveform == 0 &&',
r'''            const bool moving636=read_preamble(rt,true);
            if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636MOVING read=%d checksum=%d raw=%d wave=%d count_n=%zu data_sym=%ld\n",
                int(moving636),int(rt.wid.checksum_ok),rt.wid.raw,rt.wid.waveform,rt.counts.size(),data_start_sym_);
            if (moving636 && rt.wid.checksum_ok && rt.wid.waveform == 0 &&''')
    patch('            if (read_joint_walsh_preamble(rt)) { r = rt; return true; }',
r'''            const bool joint636=read_joint_walsh_preamble(rt);
            if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636JOINT ok=%d raw=%d check=%d count_n=%zu data_sym=%ld\n",
                int(joint636),rt.wid.raw,int(rt.wid.checksum_ok),rt.counts.size(),data_start_sym_);
            if (joint636) { r = rt; return true; }''')
    patch('        const bool first_ok = read_preamble(rt);',
r'''        const bool first_ok = read_preamble(rt);
        if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636RESTORE read=%d raw=%d check=%d count_n=%zu data_sym=%ld\n",
            int(first_ok),rt.wid.raw,int(rt.wid.checksum_ok),rt.counts.size(),data_start_sym_);''')
    f.write_text(s)
    f=src/'m110d/appd_walsh.h';s=f.read_text()
    patch('    const WidField& w = r.wid;',
r'''    const WidField& w = r.wid;
    if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636WALSH raw=%d checksum=%d K=%d inter=%d start_sym=%ld max_sym=%ld\n",
        w.raw,int(w.checksum_ok),w.constraint,w.interleaver,in.start_sym,in.max_sym);''')
    patch('        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;',
r'''        if(std::getenv("SINDRI_ENTRY636"))std::fprintf(stderr,"L636BLOCK pos=%ld q=%.17g weak=%d alt=%d decoded=%d pending=%zu\n",
            pos,bq,int(weak_block),alt_wins,r.blocks_decoded,pending.size());
        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;''')
    f.write_text(s)
    f=src/'probe.cpp';s=f.read_text()
    patch('  auto r=AppDRx(RxOptions{}).run(v,9600);',
r'''  auto r=AppDRx(RxOptions{}).run(v,9600);
  if(std::getenv("SINDRI_ENTRY636")) {
    std::fprintf(stderr,"L636FINAL acquired=%d raw=%d check=%d wave=%d inter=%d K=%d parity=%d attempted=%d blocks=%d eom=%d end_input=%d preamble=%.17g data=%.17g end=%.17g fc=%.17g clock=%.17g counts=",
      int(r.acquired),r.wid.raw,int(r.wid.checksum_ok),r.wid.waveform,r.wid.interleaver,r.wid.constraint,int(r.count_parity_ok),int(r.payload_attempted),r.blocks_decoded,int(r.eom),int(r.end_by_input),r.preamble_start_sample,r.data_start_sample,r.end_sample,r.freq_offset_hz,r.clock_ppm);
    for(int q:r.counts)std::fprintf(stderr,"%d,",q);
    std::fprintf(stderr," reason=%s\n",r.payload_skip_reason.c_str());
  }''')
    f.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0','-I'+str(src),str(f),'-o',str(o/'trace')],check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    x=ap.parse_args();root=x.root.resolve();o=x.out.resolve()
    assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD:third_party/m110-modem/src/m110d'],text=True).strip()==PIN
    o.mkdir(parents=True,exist_ok=False);build(root,o)
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')};te=env|dict(SINDRI_ENTRY636='1')
    with (o/'records.jsonl').open('x') as log:
        for seed,snr,lag,amp,fresh in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                subprocess.run([o/'probe','tx',d/'bits',d/'tx'],env=env,check=True,capture_output=True)
                wanted=np.fromfile(d/'tx',dtype=np.float64)
                echo=amp*p.delay(wanted,lag);power=np.mean(wanted[1920:-1920]**2)
                n=rng.normal(0,np.sqrt(power*10**(-snr/10)),len(wanted));y=wanted+echo+n
                arms=dict(base=y,clean=wanted+echo+n*10**(-6/20))
                if fresh:arms['null']=n
                else:
                    on=len(wanted)-1920-6*p.WORD+4*p.SPS;off=on+2*p.WORD
                    z,_=t.pulse(seed,power,5,(1350,2250));u=np.zeros_like(y);v=np.zeros_like(y)
                    u[on:on+p.PULSE_LEN]=z;v[off:off+p.PULSE_LEN]=z
                    arms.update(target=y+u,offtime=y+v)
                for arm,wave in arms.items():
                    hash=p.digest(wave)
                    if not fresh:assert hash==OLD[arm],(arm,hash)
                    f=d/'wave';wave.tofile(f)
                    stock=subprocess.run([o/'probe',f],env=env,check=True,capture_output=True,text=True)
                    trace=subprocess.run([o/'trace',f],env=te,check=True,capture_output=True,text=True)
                    assert stock.stdout==trace.stdout and stock.stderr.splitlines()==[ln for ln in trace.stderr.splitlines() if not ln.startswith('L636')]
                    got=b.parse_result(stock.stdout);exact=got[:4]==[1,1,1,240] and got[-1]==np.packbits(bits).tobytes().hex()
                    if not fresh:assert got[0]==1 and exact==(arm=='clean') and (exact or got[4]==0)
                    lines=[ln for ln in trace.stderr.splitlines() if ln.startswith('L636')]
                    final,=[ln for ln in lines if ln.startswith('L636FINAL')]
                    r=dict(seed=seed,fresh=fresh,arm=arm,wave_sha=hash,truth_direct_sample=len(wanted)-1920-7*p.WORD,
                           acquired=bool(got[0]),right_wid=bool(got[1]),eom=bool(got[2]),end_bit=got[3],blocks=got[4],exact=exact,trace_identity=True,events=lines)
                    log.write(json.dumps(r)+'\n');log.flush()
                    print(seed,arm,'exact',exact,'EOM',bool(got[2]),final,flush=True)
if __name__=='__main__':main()
