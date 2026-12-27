// SPDX-License-Identifier: GPL-3.0-or-later
// Research-only DTE-to-DTE format. Never called by the modem. No RF or production changes.
#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace frame618 {
using Bytes = std::vector<std::uint8_t>;
constexpr std::uint32_t marker = 0x4b65a5b2u;
constexpr std::uint32_t mask31 = 0x7fffffffu, prefix31 = marker >> 1;
constexpr std::size_t max_payload = 65536;
constexpr std::size_t guard = 32;

// Standard CRC-32/ISO-HDLC (reflected polynomial, initial/final xor all ones).
inline std::uint32_t crc(const Bytes& a) {
    std::uint32_t r = 0xffffffffu;
    for (auto byte : a) {
        r ^= byte;
        for (int j=0;j<8;++j) r = (r >> 1) ^ ((r & 1) ? 0xedb88320u : 0u);
    }
    return ~r;
}
inline void put32(Bytes& a, std::uint32_t u) {
    for (int j=24;j>=0;j-=8) a.push_back(std::uint8_t(u >> j));
}
inline std::uint32_t get32(const Bytes& a, std::size_t i) {
    std::uint32_t u=0; for(int j=0;j<4;++j) u=(u<<8)|a.at(i+j); return u;
}
struct Prefix {
    std::uint32_t word=0;
    std::size_t seen=0;
    void add(int b) { word=((word<<1)|std::uint32_t(b))&mask31; ++seen; }
    bool must_stuff() const { return seen>=31 && word==prefix31; }
};
inline Bytes serial(const Bytes& bytes, bool msb) {
    Bytes bits; bits.reserve(bytes.size()*8);
    for(auto b:bytes) for(int j=0;j<8;++j) bits.push_back((b>>(msb?7-j:j))&1);
    return bits;
}
inline Bytes pack(const Bytes& bits, bool msb) {
    if(bits.size()%8) throw std::invalid_argument("unaligned");
    Bytes bytes(bits.size()/8,0);
    for(std::size_t j=0;j<bits.size();++j) bytes[j/8]|=bits[j]<<(msb?7-j%8:j%8);
    return bytes;
}
inline Bytes encode_bits(const Bytes& payload) {
    if(payload.size()>max_payload) throw std::invalid_argument("payload too long");
    Bytes raw={'S','D','F','1'};
    put32(raw,static_cast<std::uint32_t>(payload.size()));
    raw.insert(raw.end(),payload.begin(),payload.end());
    put32(raw,crc(raw));
    Bytes out; out.reserve(raw.size()*8+40);
    Prefix state;
    auto emit=[&](int b){out.push_back(std::uint8_t(b));state.add(b);};
    for(auto v:raw) for(int j=7;j>=0;--j) {
        emit((v>>j)&1);
        if(state.must_stuff()) emit(1); // marker ends with 0; never emit that bit here
    }
    // Guard is not part of the raw payload or CRC. All ones cannot terminate the
    // marker (last bit 0); at least 31 ones before actual EOM prevent overlap.
    out.resize((out.size()+7)/8*8+guard,1);
    return out;
}
inline Bytes encode(const Bytes& payload,bool msb=false) {return pack(encode_bits(payload),msb);}
// Exact native bit extent is mandatory; do not trust a floored byte vector.
// Failure never exposes a partial payload. Canonical check covers guard and padding.
inline bool decode(const Bytes& bits, bool clean, bool eom, Bytes& payload) {
    payload.clear();
    if(!clean || !eom || bits.size()%8 || bits.size()<12*8+guard ||
       bits.size()>(max_payload+12)*16+guard+7) return false;
    if(std::any_of(bits.begin(),bits.end(),[](auto v){return v>1;})) return false;
    Bytes raw; Prefix state; std::size_t i=0, total=8;
    while(raw.size()<total) {
        unsigned v=0;
        for(int j=0;j<8;++j) {
            if(i>=bits.size()) return false;
            const auto bit=bits[i++]; v=(v<<1)|bit; state.add(bit);
            if(state.must_stuff()) {
                if(i>=bits.size() || bits[i++]!=1) return false;
                state.add(1);
            }
        }
        raw.push_back(std::uint8_t(v));
        if(raw.size()==8) {
            if(raw[0]!='S'||raw[1]!='D'||raw[2]!='F'||raw[3]!='1') return false;
            auto n=get32(raw,4); if(n>max_payload) return false;
            total=12+std::size_t(n);
        }
    }
    const auto expected=get32(raw,raw.size()-4);
    raw.resize(raw.size()-4);
    if(crc(raw)!=expected) return false;
    Bytes out(raw.begin()+8,raw.end());
    if(encode_bits(out)!=bits) return false;
    payload.swap(out);
    return true;
}
} // namespace frame618
