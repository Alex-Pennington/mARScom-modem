"""Short following bursts in a retained busy interval on the landed receiver."""
import subprocess
import sys
import tempfile
import tarfile
from io import BytesIO
from pathlib import Path

import trio775

SOURCE = r'''#include "appc_tx.h"
#include "appc_rx.h"
#include <cstdio>
#include <random>
#include <algorithm>
using namespace appc;
int main(int argc,char** argv) {
    if (argc!=6) return 2;
    int seed=atoi(argv[1]), size=atoi(argv[2]), blank=atoi(argv[3]), gap=atoi(argv[4]), mute=atoi(argv[5]);
    if (size<1 || size>640 || gap<0 || gap>30000 || blank<0 || blank>184) return 2;
    std::string first;
    TxConfig tx;
    tx.mode={Rate::R3200,Intlv::S};
    tx.lead_silence_s=tx.tail_silence_s=0;
    std::mt19937 gen(seed);
    std::vector<uint8_t> second,third;
    std::vector<float> pcm(2400);
    long join=0;
    for(int i=0;i<3;i++){
        std::vector<uint8_t> data(i==0?640:i==1?64:size);
        for(auto& v:data)v=uint8_t(gen());
        if(i!=0)tx.mode={Rate::R12800,Intlv::US};
        if(i==1)second=data;
        if(i==2){third=data;pcm.resize(pcm.size()+gap);join=long(pcm.size());}
        auto x=tx_passband(tx,data);
        if(i==0)x.resize(32+4*(kSyncLen+kModeBlockLen+3*kFrameLen));
        if(i==1 && mute)std::fill(x.begin(),x.end(),0);
        if(i==2)std::fill_n(x.begin(),blank*4,0.f);
        pcm.insert(pcm.end(),x.begin(),x.end());
    }
    pcm.resize(pcm.size()+12000);
    for(int arm=0;arm<3;arm++){
        RxConfig c;
        c.busy_recovery=static_cast<RxConfig::BusyRecovery>(arm);
        auto events=decode_audio(pcm,kTxRate,c);
        if(events.empty() || events[0].start_sample!=2400 || events[0].clean || events[0].eom_seen)
            return 3;
        auto a=burst_json(events[0],0,"");
        for(auto bit:events[0].bits) a+=char('0'+bit);
        if(!arm) first=a;
        if(first!=a) return 4;
        for(auto& b:events) {
            int exact=0;
            if(b.clean) {
                if(!b.eom_seen) return 5;
                if(b.start_sample==7024 && !mute && b.bits.size()==512 && b.bytes==second) exact=1;
                if(b.start_sample==join && b.bits.size()==third.size()*8 && b.bytes==third) exact=2;
                if(!exact) return 6;
            }
            std::printf("%d %ld %ld %d %s ",arm,join,b.start_sample,exact,burst_json(b,0,"").c_str());
            for(auto bit:b.bits) std::printf("%d",int(bit));
            std::puts("");
        }
    }
}
'''


def observer(text):
    anchor = 'if (inside_busy && (read || last_clean'
    test = 'probe_presence(r, k_sync, int(ref_off), 6)'
    assert text.count(anchor)==text.count(test)==1
    return text.replace(anchor, r'''if (dt.metric>0.45)
      std::fprintf(stderr,"sync %ld %.7f %ld %d\n",dt.n,dt.metric,busy_until,int(last_clean));
    '''+anchor).replace('if ('+test+' <', r'''const double score777 = probe_presence(r, k_sync, int(ref_off), 6);
      std::fprintf(stderr,"score %ld %.7f %.7f\n",n0,score777,cfg.probe_presence_min);
      if (score777 <''')


def build(repo,root):
    archive = subprocess.check_output(['git','-C',repo,'archive',trio775.PIN,'third_party/m110b-appc'])
    with tarfile.open(fileobj=BytesIO(archive)) as f:
        f.extractall(root,filter='data')
    src = root/'third_party/m110b-appc'
    (src/'trio.cpp').write_text(SOURCE)
    opts = ['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-Isrc','-I.']
    common = 'appc_tx dsp fec turbo chanest paramchan tables wav channel'.split()
    subprocess.run(opts+['-c','trio.cpp']+['src/'+u+'.cpp' for u in common],cwd=src,check=True)
    text = (src/'src/appc_rx.cpp').read_text()
    (src/'src/observe.cpp').write_text(observer(text))
    for label,rx in [('native','appc_rx'),('observe','observe')]:
        subprocess.run(opts+['src/'+rx+'.cpp','trio.o']+[u+'.o' for u in common]+
                       ['-o',root/label],cwd=src,check=True)


def test(root,seed,size,blank,near,mute):
    gap = 1200 if near else 30000
    args = list(map(str,(seed,size,blank,gap,mute)))
    def decode(label):
        return subprocess.run([root/label]+args,capture_output=True,text=True,check=True,timeout=90)
    base = decode('native')
    traced = decode('observe')
    assert base.stdout==traced.stdout
    hits = [[],[],[]]
    for line in base.stdout.splitlines():
        arm,join,start,identity = map(int,line.split(maxsplit=4)[:4])
        if identity:
            hits[arm].append(identity)
    syncs, scores = [], []
    for line in traced.stderr.splitlines():
        row=line.split()
        if row[0]=='sync' and int(row[1])==join:
            syncs.append((float(row[2]),int(row[3]),int(row[4])))
        if row[0]=='score' and int(row[1])==join:
            assert float(row[3])==0.4
            scores.append(float(row[2]))
    assert len(syncs)==3 and len(scores)==int(near and blank and mute)
    for arm,(metric,end,clean) in enumerate(syncs):
        assert (join<end)==near and (0.45<=metric<0.82)==bool(blank)
        assert clean==int(arm>0 and not mute)
        assert hits[arm].count(1)==int(arm>0 and not mute)
    print(*args,join,syncs[0][0],syncs[2][1],scores or '-',
          *[''.join(map(str,h)) or '-' for h in hits],flush=True)
    return hits,scores


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(Path(sys.argv[1]).resolve(),root)
        for seed in (7770201,7770202):
            for size,blank,mute in [(80,0,0),(80,0,1),(80,64,1),(240,64,1),(480,64,1)]:
                for near in (False,True):
                    hits,scores=test(root,seed,size,blank,near,mute)
                    expected = ([] if near else [2])
                    assert hits[0]==expected
                    for i in (1,2):
                        middle = [] if mute else [1]
                        third = not near or (mute and (not blank or (i==2 and size==480)))
                        assert hits[i]==middle+([2] if third else [])
                    if scores:
                        assert (scores[0]>=0.40)==(size==480)
        print('60 paired arm observations matched')
