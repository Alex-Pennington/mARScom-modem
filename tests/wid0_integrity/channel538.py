# SPDX-License-Identifier: GPL-3.0-or-later
"""Private oracle only. Re-synthesize counterfactual Walsh symbols through
the identical fading draw. Hold TX scale and added noise variance fixed.
"""
from lock538 import (np, WORK, Path, os, json, compile_probe, subprocess, sha256,
                     root, CASES, parts, models, generate)
from clock537 import change
from rank538 import design, word, unpack, fit
from cov538 import response, covariance, band, factor, solve, real, LOADS
import shutil

DEST = Path('channel538')
# Return simulated samples just before white noise, and also filtered
# complex samples at every integer coordinate. Dump to private pipes only.
END = r"""
    int idx=std::stoi(argv[11]);
    block538=idx;
    auto send=[](const auto& v){
        if(std::fwrite(v.data(),sizeof(v[0]),v.size(),stdout)!=v.size())std::abort();
    };
    auto original=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
    send(original); send(noisy538);
    send(before538);
    send(to_baseband(original,kSampleRate,4));
    std::fwrite(&stats.noise_var,sizeof(double),1,stdout);
    cfg.snr_db=std::numeric_limits<double>::infinity();
    auto emit=[&](){
        auto signal=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
        send(before538);
        send(to_baseband(signal,kSampleRate,4));
    };
    emit();
    for(int j=0;j<40;++j){
        for(int d=0;d<4;++d){
            if(actual538[j]==d)continue;
            symbol538=j; digit538=d;
            emit();
        }
    }
    symbol538=-1;
    for(int j=0;j<40;++j)std::fputc(actual538[j],stdout);
    // One complete alternate word through normal TX coding, no dibit edits.
    if((idx+1)*5>int(payload.size()))std::abort();
    if(std::fread(&payload[idx*5],1,5,stdin)!=5)std::abort();
    emit();
}
"""


def build():
    DEST.mkdir(mode=0o700,exist_ok=True)
    if (DEST/'probe').exists():
        return
    for sub in ('m110d','channel'):
        shutil.copytree(WORK/sub,DEST/sub,dirs_exist_ok=True)
    header = DEST/'channel/appe_channel.h'
    key = '    st.noise_var = 0;'
    header.write_text(change(header.read_text(),key,'    before538=y;\n'+key))
    key = "    run_biquads(audio_filter(c, fs), y);"
    header.write_text(change(header.read_text(),key,"    noisy538=y;\n"+key))
    src = (WORK/'bench.cpp').read_text().split('    auto audio=appe::apply(')[0]
    src = '#include <vector>\nstd::vector<double> before538,noisy538;\n'+src
    src = change(src,'namespace {','''namespace {
double peak538=0;
int symbol538=-1,digit538=-1,block538=-1,actual538[40];''')
    src = change(src,'const int dibit = 2 * symbols[2 * j] + symbols[2 * j + 1];',
                 '''int dibit = 2 * symbols[2 * j] + symbols[2 * j + 1];
                if(int(block/p.input_bits)==block538){
                    actual538[j]=dibit;
                    if(symbol538==j)dibit=digit538;
                }''')
    src = change(src,'    for (auto& value : audio) value *= 0.9 / peak;',
                 '''    if(!peak538)peak538=peak;
    for (auto& value : audio) value *= 0.9 / peak538;''')
    src = src[:src.index('    for(unsigned char b:payload) std::printf')]+src[src.index('    appe::Config cfg;'):]
    (DEST/'bench.cpp').write_text(src+END)
    compile_probe(DEST)


def bank(s,i,truth,rival,pos,f,n):
    path = root/str(s)
    t,order,seed,digest,_ = json.loads((path/'receiver').read_text())
    args = [DEST/'probe',t[0],'short',*t[1:9],i,order,'unused','unused']
    env = dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed))
    alt = np.packbits(np.roll((rival>>np.arange(40))&1,6)).tobytes()
    assert word(unpack(alt.hex()))==rival
    total = (path/'audio').stat().st_size//8
    times = pos+2*np.arange(n)
    at = np.floor(times).astype(int)
    u = times-at
    rot = np.exp(-2j*np.pi*f*times/9600)
    def readvec(dtype,count):
        b = proc.stdout.read(np.dtype(dtype).itemsize*count)
        assert len(b)==count*np.dtype(dtype).itemsize
        return np.frombuffer(b,dtype)
    def readpair():
        a = readvec('f8',total)
        x = readvec('c16',total)
        return a,(x[at]*(1-u)+x[at+1]*u)*rot
    with subprocess.Popen(list(map(str,args)),env=env,stdout=subprocess.PIPE,stdin=subprocess.PIPE) as proc:
        proc.stdin.write(alt)
        proc.stdin.flush()
        assert sha256(readvec('f8',total)).hexdigest()==digest
        noisy = readvec("f8",total)
        before,y = readpair()
        sd = np.sqrt(readvec('f8',1)[0])
        center,z = readpair()
        np.testing.assert_array_equal(before,center)
        indices = np.flatnonzero(design(np.array([truth]))[0]==0)
        full = np.zeros((160,total))
        grid = np.zeros((160,n),complex)
        for j in indices:
            a,b = readpair()
            full[j] = a-center
            grid[j] = b-z
        actual = readvec('u1',40)
        np.testing.assert_array_equal(np.flatnonzero(design(np.array([truth]))[0]),4*np.arange(40)+actual)
        a,b = readpair()
        assert not proc.stdout.read() and proc.wait()==0
    row = design(np.array([rival]))[0]
    np.testing.assert_allclose(row@full,a-center,rtol=0,atol=1e-10)
    np.testing.assert_allclose(row@grid,b-z,rtol=0,atol=1e-10)
    return full,grid,y,z,sd,noisy-center


def compare(label,words,truth,k,x,noise):
    rows = design(words)
    dist = ((rows@(x@x.T))*rows).sum(1)
    slope = -2*rows@(x@noise)
    gap = dist+slope
    assert np.max(abs(rows[words==truth]@x))<1e-10
    cross = -dist[k]/slope[k] if slope[k]<0 else None
    print(label,'rank',1+int((gap<-1e-8).sum()),'winner errors',
          int(truth^words[gap.argmin()]).bit_count(),'fixed rival cross',
          round(float(cross),5) if cross else '-','margin over best rival',
          round(float(gap[words!=truth].min()),6),flush=True)
    return gap


def main():
    build()
    h = generate(['impulse'])[1][0]
    s = CASES[0][0]
    bits = unpack((root/str(s)/'reference').read_text())
    for data in parts(*CASES[0]):
        i,z,clean,noise,pos,f,scale,raw,phase,freq = data
        truth = word(bits[40*i:40*i+40])
        selected = []
        for m,w,_ in models(s,i,z,phase,freq):
            words = np.unique(np.r_[w,truth])
            m.y = np.stack([clean,clean+.5*noise,clean+noise])
            x = (m.bank*fit(m,truth,4)[:,0]).sum(2).reshape(160,-1)
            rows = design(words)
            score = ((rows@(x@x.conj().T).real)*rows).sum(1)-2*rows@(x.conj()@(clean+noise)).real
            selected.append(np.argmin(np.where(words==truth,np.inf,score)))
        k = selected[0]
        print('block',i,'same rival',k==selected[1],'errors',int(words[k]^truth).bit_count(),flush=True)
        full,grid,y,signal,sd,white = bank(s,i,truth,words[k],pos,f,len(noise))
        np.testing.assert_allclose(signal,clean,atol=1e-9,rtol=0)
        np.testing.assert_allclose(y-signal,noise,atol=1e-9,rtol=0)
        np.testing.assert_allclose(sd,scale,atol=1e-10,rtol=0)
        # A whole-burst white innovation on the transmitter side of the
        # passband filter, then the exact channel on the locked grid.
        np.testing.assert_allclose(white[:len(raw)],sd*raw,rtol=0,atol=1e-12)
        compare('white',words,truth,k,full,white)
        kernel,undo,_ = response(h,pos,f,len(noise))
        a = band(covariance(kernel),len(noise))
        for load in LOADS:
            ch = factor(a,load)
            compare(str(load),words,truth,k,solve(ch,real(grid,undo)),solve(ch,real(noise[None],undo))[0])


if __name__=='__main__':
    main()
