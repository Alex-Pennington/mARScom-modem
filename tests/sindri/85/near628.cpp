// SPDX-License-Identifier: GPL-3.0-or-later
// Offline, observational marker-free C85 diagnostic; no receiver policy changes.
#include "appc_tx.h"
#include "appc_rx.h"
#include "channel.h"
#include "channel/appe_channel.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <random>
#include <string>
#include <vector>

using namespace appc;
using Bits=std::vector<uint8_t>;
constexpr size_t offset=128*8, duration=8*9600;
Bits marker(){Bits m;for(int i=31;i>=0;--i)m.push_back((kEom>>i)&1);return m;}
std::vector<size_t> roll(const Bits& b){uint32_t r=0;std::vector<size_t> out;for(size_t i=0;i<b.size();++i){r=(r<<1)|b[i];if(i>=31&&r==kEom)out.push_back(i-31);}return out;}
std::vector<size_t> literal(const Bits& b){const auto m=marker();std::vector<size_t> out;for(size_t i=0;i+32<=b.size();++i)if(std::equal(m.begin(),m.end(),b.begin()+i))out.push_back(i);return out;}
void check(const Bits& p){auto b=bytes_to_bits(p,false);auto m=marker();b.insert(b.end(),m.begin(),m.end());assert(roll(b)==std::vector<size_t>{8*p.size()});assert(literal(b)==roll(b));}
Bits rngbytes(size_t n,std::mt19937& g){Bits b(n);for(auto& x:b)x=uint8_t(g());return b;}
void bits(const Bits& b){for(auto x:b)std::putchar('0'+x);}
uint64_t hash(const std::vector<float>& b){uint64_t h=14695981039346656037ull;for(float x:b){uint32_t q;std::memcpy(&q,&x,4);h^=q;h*=1099511628211ull;}return h;}
std::vector<float> filter(std::vector<float> audio){appe::Config c;c.bp_lo_hz=300;c.bp_hi_hz=2700;std::vector<double> d(audio.begin(),audio.end());appe::run_biquads(appe::audio_filter(c,int(kTxRate)),d);return {d.begin(),d.end()};}
void reports(const std::vector<float>& a,const TxConfig& tx,const Bits& first,const Bits& following,size_t join,bool null){
    RxConfig cfg;cfg.busy_recovery=RxConfig::BusyRecovery::probes;
    auto out=decode_audio(a,kTxRate,cfg);
    int fi=0,se=0,fx=0,sx=0,wrong=0,extra=0;
    for(const auto& b:out){
        bool f=!null&&std::abs(b.start_sample-long(tx.lead_silence_s*kTxRate))<=120;
        bool s=!null&&std::abs(b.start_sample-long(join))<=120;
        const bool accept=b.clean&&b.eom_seen;
        bool mode=b.mode.rate==tx.mode.rate&&b.mode.intlv==tx.mode.intlv;
        const auto& p=f?first:following;
        bool exact=(f||s)&&mode&&b.bits==bytes_to_bits(p,false)&&b.bytes==p;
        fi+=f;se+=s;fx+=f&&accept&&exact;sx+=s&&accept&&exact;
        wrong+=(f||s)&&accept&&!exact;extra+=!(f||s)&&accept;
        std::printf("REPORT start=%ld mode=%s f=%d s=%d exact=%d clean=%d eom=%d B=%d blocks=%zu bitlen=%zu bytes=%zu start_s=%.17g end_s=%.17g freq=%.17g metric=%.17g header=%d frames=%d probes=%d signs=%d slips=%d variant=%d settled=%d end=%s payload=",b.start_sample,mode_name(b.mode).c_str(),f,s,exact,b.clean,b.eom_seen,b.second_pass,b.blocks.size(),b.bits.size(),b.bytes.size(),b.start_s,b.end_s,b.freq_offset_hz,b.detect_metric,b.mode_from_header,b.frames,b.probes,b.probe_sign_errors,b.slips,b.variant,b.variant_settled,b.end_reason.c_str());
        bits(b.bits);std::printf(" packed=");for(auto x:b.bytes)std::printf("%02x",x);std::puts("");
        for(const auto& q:b.blocks)std::printf("BLOCK %d %.17g %.17g %.17g %ld %ld %d\n",q.index,q.snr_db,q.raw_ber,q.soft_ber,q.reencode_errors,q.reencode_compared,q.erased);
    }
    std::printf("OUT reports=%zu first=%d following=%d first_exact=%d following_exact=%d wrong=%d extra=%d\n",out.size(),fi,se,fx,sx,wrong,extra);
}
struct Group{uint64_t seed;const char* channel;int snr;};
const Group groups[]={{6280101,"awgn",27},{6280102,"moderate",30},{6280103,"poor",36},{6280104,"poor",30}};
void run(Group g){
    TxConfig tx;tx.mode={Rate::R6400,Intlv::S};tx.tail_silence_s=0;
    TxConfig nxt=tx;nxt.lead_silence_s=0;
    std::mt19937 r(0x628fe11du^uint32_t(g.seed));
    size_t block=info_bits_per_block(tx.mode)/8;assert(block==864);
    Bits longp=rngbytes(block+96,r),following=rngbytes(96,r);
    Bits shortp(longp.begin(),longp.begin()+128);
    check(shortp);check(following);
    const size_t af=size_t(tx.lead_silence_s*kTxRate)+36,at=size_t(tx.lead_silence_s*kTxRate)+kSyncLen*4-36;
    for(int arm:{1,8,0}){
        Bits p=shortp;
        if(arm){
            auto data=bytes_to_bits(longp,false),m=marker();
            if(arm==1)m[9]^=1;else for(int i=1;i<32;i+=4)m[i]^=1;
            std::copy(m.begin(),m.end(),data.begin()+offset);
            p=bits_to_bytes(data,false);
            assert(bytes_to_bits(p,false)==data);
            assert(std::equal(shortp.begin(),shortp.end(),p.begin()));
        }
        check(p);
        auto bb=tx_baseband(tx,p),after=tx_baseband(nxt,following);
        size_t join=bb.size();bb.insert(bb.end(),after.begin(),after.end());assert(bb.size()<duration);bb.resize(duration);
        const auto clean=filter(upconvert(bb,tx.level));
        for(bool ideal:{true,false}){
            ChannelConfig c;assert(channel_preset(ideal?"awgn":g.channel,c));c.seed=g.seed;c.snr_db=ideal?100:g.snr;
            std::fprintf(stderr,"CASE %llu %d %d\n",(unsigned long long)g.seed,arm,ideal);
            auto a=filter(apply_channel(bb,kTxRate,c,tx.level,af,at));
            std::printf("INPUT seed=%llu arm=%d ideal=%d channel=%s snr=%g join=%zu cleanhash=%016llx renderhash=%016llx n=%zu first=", (unsigned long long)g.seed,arm,ideal,c.name.c_str(),c.snr_db,join,(unsigned long long)hash(clean),(unsigned long long)hash(a),a.size());
            bits(bytes_to_bits(p,false));std::printf(" next=");bits(bytes_to_bits(following,false));std::puts("");
            reports(a,tx,p,following,join,false);
        }
    }
}
void nulls(){
    TxConfig tx;tx.mode={Rate::R6400,Intlv::S};
    for(uint64_t seed:{6280201u,6280202u}){
        std::mt19937 g(seed);std::normal_distribution<float> norm(0,.01f);std::vector<float> a(duration);for(auto& x:a)x=norm(g);a=filter(a);
        std::fprintf(stderr,"CASE %llu -1 0\n",(unsigned long long)seed);
        std::printf("NULL seed=%llu renderhash=%016llx n=%zu\n",(unsigned long long)seed,(unsigned long long)hash(a),a.size());
        reports(a,tx,{}, {},0,true);
    }
}
int main(int argc,char** argv){
    if(argc!=2)return 2;
    std::string sel=argv[1];
    if(sel=="all"||sel=="first")for(int i=0;i<2;++i)run(groups[i]);
    if(sel=="all"||sel=="second")for(int i=2;i<4;++i)run(groups[i]);
    if(sel=="all"||sel=="nulls")nulls();
    return sel=="all"||sel=="first"||sel=="second"||sel=="nulls"?0:2;
}
