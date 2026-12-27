// SPDX-License-Identifier: GPL-3.0-or-later
#include "framing618.h"
#include "appc_tx.h"
#include "appc_rx.h"
#include "channel.h"
#include "channel/appe_channel.h"
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <random>
#include <string>
#include <vector>

using frame618::Bytes;
using namespace appc;
static_assert(frame618::marker==kEom,"source marker differs");

Bytes eombits() {
    Bytes m; for(int i=31;i>=0;--i)m.push_back((kEom>>i)&1); return m;
}
// Independent reference scan mirrors native find_eom's every-bit comparison
// without using encoder state. For test performance use a rolling 32-bit word.
std::vector<size_t> markers(const Bytes& b) {
    std::uint32_t r=0; std::vector<size_t> out;
    for(size_t i=0;i<b.size();++i) {
        r=(r<<1)|b[i];
        if(i>=31 && r==kEom)out.push_back(i-31);
    }
    return out;
}
std::vector<size_t> literal_markers(const Bytes& b) {
    auto m=eombits(); std::vector<size_t> out;
    for(size_t i=0;i+32<=b.size();++i)
        if(std::equal(m.begin(),m.end(),b.begin()+i))out.push_back(i);
    return out;
}
Bytes randbytes(size_t n,std::mt19937& rng) {
    Bytes v(n);for(auto& b:v)b=uint8_t(rng());return v;
}
void inject(Bytes& bits,size_t off) {
    const auto m=eombits(); assert(off+m.size()<=bits.size());
    std::copy(m.begin(),m.end(),bits.begin()+off);
}
std::uint64_t hash(const std::vector<float>& x) {
    std::uint64_t h=14695981039346656037ull;
    for(float a:x){std::uint32_t q;std::memcpy(&q,&a,4);h^=q;h*=1099511628211ull;}return h;
}
std::size_t checks=0, bitorder=0, overlap=0, mut=0, truncations=0, quality=0, append=0, states=0, embedded=0;
size_t minextra=SIZE_MAX,maxextra=0; double sumextra=0;
void check(const Bytes& original,bool fault=false) {
    const auto bits=frame618::encode_bits(original);
    Bytes out;
    assert(frame618::decode(bits,true,true,out)&&out==original);++checks;
    for(bool msb:{false,true}) {
        const auto wire=frame618::encode(original,msb);
        assert(bytes_to_bits(wire,msb)==bits);++bitorder;
    }
    auto test=bits;auto m=eombits();test.insert(test.end(),m.begin(),m.end());test.resize(test.size()+64,0);
    assert(markers(test)==std::vector<size_t>{bits.size()});++overlap;
    size_t delta=bits.size()/8-original.size();minextra=std::min(minextra,delta);maxextra=std::max(maxextra,delta);sumextra+=delta;
    if(!fault)return;
    assert(literal_markers(test)==markers(test));
    for(size_t i=0;i<bits.size();++i) {
        Bytes p(bits.begin(),bits.begin()+i);
        assert(!frame618::decode(p,true,true,out)&&out.empty());++truncations;
        p=bits;p[i]^=1;
        assert(!frame618::decode(p,true,true,out)&&out.empty());++mut;
    }
    for(int shift=1;shift<=8;++shift) {
        Bytes s(bits.begin()+shift,bits.end());
        assert(!frame618::decode(s,true,true,out));++append;
    }
    for(auto tail:{Bytes(8,0),Bytes(8,1),bits}) {
        auto p=bits;p.insert(p.end(),tail.begin(),tail.end());
        assert(!frame618::decode(p,true,true,out));++append;
    }
    for(auto flags:{std::pair<bool,bool>{0,0},{1,0},{0,1}}) {
        assert(!frame618::decode(bits,flags.first,flags.second,out));++quality;
    }
}
void properties() {
    assert(frame618::crc(Bytes{'1','2','3','4','5','6','7','8','9'})==0xcbf43926u);
    auto m=eombits();
    // All prefix-state transitions. Check independent literal suffix predicate
    // for the encoder's state, and show required stuffed bit prevents full EOM.
    for(size_t n=0;n<32;++n)for(int b=0;b<2;++b) {
        Bytes p(m.begin(),m.begin()+n);frame618::Prefix st;
        for(auto q:p)st.add(q);
        auto expected=[&]{return p.size()>=31&&std::equal(m.begin(),m.begin()+31,p.end()-31);};
        assert(st.must_stuff()==expected());
        if(st.must_stuff()){p.push_back(1);st.add(1);}
        p.push_back(b);st.add(b);assert(st.must_stuff()==expected());
        if(st.must_stuff()){p.push_back(1);st.add(1);}
        assert(literal_markers(p).empty());++states;
    }
    check({},true);
    for(int a=0;a<256;++a)check(Bytes{uint8_t(a)});
    for(int a=0;a<65536;++a)check(Bytes{uint8_t(a>>8),uint8_t(a)});
    std::mt19937 g(6180101);
    for(auto pos:{0,1,2,3,4,5,6,7,31,32,33,6864,6879,6880,6881,6911,6912,6913,6919,13820}) {
        Bytes x=frame618::serial(randbytes((pos+32+63)/8,g),true);
        inject(x,pos);
        auto found=markers(x); assert(std::find(found.begin(),found.end(),size_t(pos))!=found.end());
        check(frame618::pack(x,true), pos<64);++embedded;
    }
    Bytes rep;for(int j=0;j<64;++j)rep.insert(rep.end(),m.begin(),m.end());
    check(frame618::pack(rep,true),true);
    Bytes rp;for(int j=0;j<64;++j)rp.insert(rp.end(),m.begin(),m.begin()+31);
    rp.resize((rp.size()+7)/8*8,1);check(frame618::pack(rp,true),true);
    for(size_t n:{1,31,32,33,859,860,861,862,863,864,865,1718,1720,1724,1728,4096,65536}) {
        check(Bytes(n,0),n<64);check(Bytes(n,255),n<64);check(randbytes(n,g),n<64);
    }
    std::mt19937 h(6180102);
    for(int j=0;j<256;++j)check(randbytes(h()%4097,h),j<4);
    // Different valid frames are accepted: no authentication or replay assertion.
    Bytes a{1,2,3},b{4,5,6},decoded;
    assert(frame618::decode(frame618::encode_bits(b),true,true,decoded)&&decoded==b&&decoded!=a);
    bool large=false;try{frame618::encode_bits(Bytes(frame618::max_payload+1));}
    catch(const std::invalid_argument&){large=true;}assert(large);
    std::printf("PROPERTIES %zu roundtrips %zu bit_orders %zu eom_boundaries %zu state_transitions %zu injected %zu truncations %zu onebit %zu shifted_appended %zu quality_gates overhead_min=%zu max=%zu mean=%.6f\n",
       checks,bitorder,overlap,states,embedded,truncations,mut,append,quality,minextra,maxextra,sumextra/checks);
}
struct Fixture {
    uint64_t seed;const char* channel;const char* tail;
};
const Fixture panel[]={{6181101,"awgn","successor"},{6181102,"awgn","noise"},
                       {6181103,"poor","successor"},{6181104,"poor","noise"},
                       {6181105,"awgn","orphan"},{6181106,"poor","orphan"}};
void native(Fixture f,const std::string& kind) {
    TxConfig tx; tx.mode={Rate::R6400,Intlv::S};tx.tail_silence_s=0;
    TxConfig nxt=tx;nxt.lead_silence_s=0;
    const size_t block=info_bits_per_block(tx.mode)/8;
    std::mt19937 g(0x618fe11du^uint32_t(f.seed));
    Bytes longp=randbytes(block+64+g()%64,g);
    const size_t mark=64+g()%65;
    Bytes shortp(longp.begin(),longp.begin()+mark), early=longp;
    // Intended raw short/early same first block but no repetition of old seeds.
    auto q=bytes_to_bits(early,false);inject(q,mark*8);
    early=bits_to_bytes(q,false);std::fill(early.begin()+mark+4,early.begin()+block,0);
    Bytes first=kind=="short"?shortp:kind=="early"?early:longp;
    Bytes second=randbytes(96,g),orphan=randbytes(block+100,g);
    // Hold absolute input duration and normalize noise over common unmodified sync.
    const size_t af=size_t(tx.lead_silence_s*kTxRate)+36;
    const size_t at=size_t(tx.lead_silence_s*kTxRate)+kSyncLen*4-36;
    const size_t n=size_t(8*kTxRate);
    for(bool framed:{false,true}) {
        const Bytes wf=framed?frame618::encode(first):first, ws=framed?frame618::encode(second):second;
        auto bb=tx_baseband(tx,wf);const size_t join=bb.size();
        if(std::string(f.tail)=="successor") {
            auto b=tx_baseband(nxt,ws);bb.insert(bb.end(),b.begin(),b.end());
        } else if(std::string(f.tail)=="orphan") {
            // An unrelated late block, no new initial sync. Remove filter tail
            // of original burst and leading unrelated preamble+first full block.
            auto s=tx_symbols(nxt,framed?frame618::encode(orphan):orphan);
            s.erase(s.begin(),s.begin()+kSyncLen+kModeBlockLen+intlv_frames(tx.mode.intlv)*kFrameLen);
            auto h=rrc_taps(4,0.35,8);
            std::vector<cf> up(s.size()*4+h.size());for(size_t j=0;j<s.size();++j)up[j*4]=s[j]*4.f;
            auto t=fir_same(up,h);for(auto& v:t)v*=0.5f;
            // Actual symbol grid joins after last frame (exclude filter extension).
            const size_t grid=size_t(tx.lead_silence_s*kTxRate)+tx_symbols(tx,wf).size()*4;
            bb.resize(grid);bb.insert(bb.end(),t.begin(),t.end());
        }
        assert(bb.size()<n);bb.resize(n);
        ChannelConfig c;assert(channel_preset(f.channel,c));c.seed=f.seed;c.snr_db=36;
        auto audio=apply_channel(bb,kTxRate,c,tx.level,af,at);
        appe::Config afilt;afilt.bp_lo_hz=300;afilt.bp_hi_hz=2700;
        std::vector<double> filtered(audio.begin(),audio.end());
        appe::run_biquads(appe::audio_filter(afilt,int(kTxRate)),filtered);
        audio.assign(filtered.begin(),filtered.end());
        RxConfig cfg;cfg.busy_recovery=RxConfig::BusyRecovery::probes;
        auto t0=std::chrono::steady_clock::now();auto bursts=decode_audio(audio,kTxRate,cfg);
        auto dt=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count();
        std::printf("INPUT %llu %s %s %s %d userbytes=%zu wirebytes=%zu join=%zu hash=%016llx n=%zu wallms=%.3f\n",
            (unsigned long long)f.seed,f.channel,f.tail,kind.c_str(),int(framed),first.size(),wf.size(),join,(unsigned long long)hash(audio),audio.size(),dt);
        int nf=0,ns=0,wrong=0,extra=0,native_exact=0,earlywrong=0;
        for(const Burst& b:bursts) {
            bool isfirst=std::abs(b.start_sample-long(tx.lead_silence_s*kTxRate))<=120;
            bool issecond=std::string(f.tail)=="successor" && std::abs(b.start_sample-long(join))<=120;
            Bytes out;bool accept=framed?frame618::decode(b.bits,b.clean,b.eom_seen,out):b.clean&&b.eom_seen;
            if(!framed)out=b.bytes;
            const bool exactnative=(isfirst||issecond)&&b.mode.rate==tx.mode.rate&&b.mode.intlv==tx.mode.intlv&&
              b.bits.size()==(isfirst?wf:ws).size()*8&&b.bytes==(isfirst?wf:ws)&&b.clean&&b.eom_seen;
            const bool exact=accept&&(isfirst||issecond)&&b.mode.rate==tx.mode.rate&&b.mode.intlv==tx.mode.intlv&&
              out==(isfirst?first:second)&&(framed||b.bits.size()==out.size()*8);
            native_exact+=exactnative;
            nf+=isfirst&&exact;ns+=issecond&&exact;wrong+=accept&&(isfirst||issecond)&&!exact;extra+=accept&&!(isfirst||issecond);
            if(isfirst&&b.clean&&b.eom_seen&&!exactnative)++earlywrong;
            std::printf("BURST %ld mode=%s first=%d second=%d bits=%zu clean=%d eom=%d B=%d blocks=%zu native_exact=%d app_accept=%d user_exact=%d end=%.9f\n",
               b.start_sample,mode_name(b.mode).c_str(),isfirst,issecond,b.bits.size(),b.clean,b.eom_seen,b.second_pass,b.blocks.size(),exactnative,accept,exact,b.end_s);
        }
        std::printf("OUT first=%d second=%d expected_second=%d wrong=%d extra=%d native_exact=%d native_wrong_first=%d reports=%zu\n",
            nf,ns,std::string(f.tail)=="successor",wrong,extra,native_exact,earlywrong,bursts.size());
    }
}
void extra_controls() {
    // Additional independent nulls and component boundary cost (no new signal replay).
    for(uint64_t seed:{6181201u,6181202u}) {
        std::mt19937 g(seed);std::normal_distribution<float> normal(0.f,.01f);
        std::vector<float> audio(76800);for(auto& x:audio)x=normal(g);
        appe::Config f;f.bp_lo_hz=300;f.bp_hi_hz=2700;
        std::vector<double> filtered(audio.begin(),audio.end());
        appe::run_biquads(appe::audio_filter(f,int(kTxRate)),filtered);
        audio.assign(filtered.begin(),filtered.end());
        RxConfig cfg;cfg.busy_recovery=RxConfig::BusyRecovery::probes;
        auto bursts=decode_audio(audio,kTxRate,cfg);
        int clean=0,eom=0,accepted=0;Bytes out;
        for(auto& b:bursts){clean+=b.clean;eom+=b.eom_seen;accepted+=frame618::decode(b.bits,b.clean,b.eom_seen,out);}
        std::printf("NULL %llu reports=%zu eom=%d native_clean=%d application_accept=%d hash=%016llx\n",
            (unsigned long long)seed,bursts.size(),eom,clean,accepted,(unsigned long long)hash(audio));
        assert(!accepted);
    }
    for(auto rate:{Rate::R3200,Rate::R6400}) {
        TxConfig tx;tx.mode={rate,Intlv::S};
        size_t block=info_bits_per_block(tx.mode)/8;
        std::mt19937 g(6181301);
        for(auto n:{block-21,block-20,block-19,block-5,block-4,block-3}) {
            auto a=randbytes(n,g),w=frame618::encode(a);
            auto x=tx_symbols(tx,a),y=tx_symbols(tx,w);
            auto blocks=[&](size_t sz){return (sz+4+block-1)/block;};
            std::printf("COST %s user=%zu wire=%zu raw_blocks=%zu framed_blocks=%zu extra_symbols=%zu\n",
              mode_name(tx.mode).c_str(),n,w.size(),blocks(n),blocks(w.size()),y.size()-x.size());
        }
    }
}
int main(int argc,char** argv) {
    if(argc==2&&std::string(argv[1])=="properties"){properties();return 0;}
    if(argc==2&&std::string(argv[1])=="extra"){extra_controls();return 0;}
    if(argc!=2||std::string(argv[1])!="native")return 2;
    for(auto f:panel) for(const char* k:{"short","early","long"}) {
        if(std::string(f.tail)=="orphan"&&std::string(k)!="short")continue;
        native(f,k);
    }
}
