"""Paired buffered Appendix C suppression test on unmodified landed sources."""
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

PIN = '7277795f3b98a300d80f2be224141048cc38aed0'
SOURCE = r"""
#include "appc_tx.h"
#include "appc_rx.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <stdexcept>
using namespace appc;

static void check(bool ok) {
    if (!ok) throw std::runtime_error("unexpected paired observation");
}

int main(int argc,char** argv) {
    if (argc!=2) return 2;
    int seed=std::atoi(argv[1]);
    TxConfig tx;
    tx.mode={Rate::R3200,Intlv::S};
    tx.lead_silence_s=tx.tail_silence_s=0;
    std::mt19937 gen(seed);
    std::vector<uint8_t> truth;
    std::vector<std::vector<float>> parts;
    for (int i=0;i<3;i++) {
        std::vector<uint8_t> data(i==2?64:640);
        for (auto& b:data) b=uint8_t(gen());
        if (i==2) truth=data;
        auto x=tx_passband(tx,data);
        if (i!=2) x.resize(32+4*(kSyncLen+kModeBlockLen+3*kFrameLen));
        parts.push_back(x);
    }
    struct Case {const char *name; int gap, blank, cap; bool mute;};
    using Policy=RxConfig::BusyRecovery;
    check(RxConfig{}.max_bursts==1000 && RxConfig{}.busy_recovery==Policy::off);
    for (Case t : {Case{"slot",14400,0,2,false},Case{"slot_control",14400,0,2,true},
                   Case{"strong",11000,0,1000,false},Case{"weak",11000,151,1000,false},
                   Case{"weak_control",11000,151,1000,true},Case{"outside",14400,151,1000,false}}) {
        std::vector<float> pcm(2400);
        for (int i=0;i<2;i++) {
            if (t.mute && i==1) pcm.resize(pcm.size()+parts[i].size());
            else pcm.insert(pcm.end(),parts[i].begin(),parts[i].end());
        }
        pcm.resize(pcm.size()+t.gap);
        const long join=long(pcm.size());
        pcm.insert(pcm.end(),parts[2].begin(),parts[2].end());
        std::fill_n(pcm.begin()+join,t.blank*4,0.f);
        pcm.resize(pcm.size()+2400);
        std::vector<Burst> base;
        for (Policy policy : {Policy::off,Policy::direct,Policy::probes}) {
            RxConfig cfg;
            cfg.max_bursts=t.cap;
            cfg.busy_recovery=policy;
            auto rows=decode_audio(pcm,kTxRate,cfg);
            if (policy==Policy::off) base=rows;
            check(!rows.empty() && !base.empty());
            const auto& a=rows.front();
            check(!a.clean && !a.eom_seen && a.start_sample==2400 &&
                  a.bits==base.front().bits && a.bytes==base.front().bytes &&
                  burst_json(a,0,"")==burst_json(base.front(),0,""));
            int exact=0, wrong=0, middle=0;
            double end=-1,peak=0;
            for (auto& r:rows) {
                bool hit=std::abs(r.start_sample-join)<=8 && r.eom_seen &&
                         r.clean && r.bits.size()==512 && r.bytes==truth;
                exact+=hit;
                wrong+=r.clean && !hit;
                if (std::abs(r.start_sample-7024)<=8) {
                    ++middle;
                    check(!r.clean && !r.eom_seen && r.detect_metric>=0.82);
                    end=r.end_s*kTxRate;
                    check(r.start_sample<a.end_s*kTxRate);
                }
                if (std::abs(r.start_sample-join)<=8) peak=r.detect_metric;
            }
            std::printf("%d %s %d %zu %d %d %d %.0f %.0f %ld %.6f\n",seed,t.name,
                        int(policy),rows.size(),exact,wrong,middle,a.end_s*kTxRate,end,join,peak);
            std::fflush(stdout);
        }
    }
}
"""


def build(repo, root):
    with subprocess.Popen(['git','-C',repo,'archive',PIN,'third_party/m110b-appc'],
                          stdout=subprocess.PIPE) as proc:
        with tarfile.open(mode='r|',fileobj=proc.stdout) as archive:
            archive.extractall(root,filter='data')
        assert proc.wait()==0
    src = root/'third_party/m110b-appc'
    (src/'trio.cpp').write_text(SOURCE)
    units = 'appc_tx dsp fec turbo chanest paramchan tables wav channel appc_rx'.split()
    subprocess.run(['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-Isrc','-I.',
                    'trio.cpp',*['src/'+v+'.cpp' for v in units],'-o',root/'trio'],cwd=src,check=True)


def run(repo):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(repo,root)
        for seed in (7750201,7750202):
            subprocess.run([root/'trio',str(seed)],timeout=240,check=True)


def check(log):
    cases = ('slot','slot_control','strong','weak','weak_control','outside')
    pending = {(seed,k,arm) for seed in (7750201,7750202) for k in cases for arm in range(3)}
    for line in log.read_text().splitlines():
        s,k,a,n,hit,wrong,middle,first,end,join,metric = line.split()
        pending.remove((int(s),k,int(a)))
        extra = int(a)!=0 and not k.endswith('_control')
        lost = extra and k in ('slot','weak')
        assert int(n)==1+int(extra)+int(not lost)
        assert int(hit)==int(not lost) and int(wrong)==0 and int(middle)==int(extra)
        assert float(first)<float(join)
        if extra:
            assert (float(end)>float(join))==(k in ('strong','weak'))
        if not lost:
            assert (.30<=float(metric)<.45 if k.startswith('weak') or k=='outside'
                    else float(metric)>=.82)
    assert not pending
    print('36 paired observations verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(Path(sys.argv[1]).resolve())
