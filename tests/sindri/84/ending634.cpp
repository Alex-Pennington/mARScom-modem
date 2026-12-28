// Public synthetic no-EOM/true-EOM waveform generator, no modem change.
#include "api/modem_tx.h"
#include <fstream>
#include <iterator>
#include <string>
using namespace m110a::api;
int main(int argc,char** argv) {
    if(argc!=4 || (std::string(argv[1])!="0" && std::string(argv[1])!="1")) return 2;
    std::ifstream in(argv[2],std::ios::binary);
    if(!in) return 3;
    std::vector<uint8_t> payload((std::istreambuf_iterator<char>(in)),{});
    auto cfg=TxConfig::for_mode(Mode::M600_SHORT);
    cfg.include_eom=std::string(argv[1])=="1";
    cfg.include_leading_symbols=false;
    cfg.sample_rate=48000; cfg.carrier_freq=1800; cfg.amplitude=0.32f;
    cfg.use_pulse_shaping=true; cfg.soft_ramp_ms=0;
    ModemTX tx(cfg);
    auto res=tx.encode(payload);
    if(!res.ok()) return 4;
    const auto& audio=res.value();
    std::ofstream out(argv[3],std::ios::binary);
    out.write(reinterpret_cast<const char*>(audio.data()),audio.size()*sizeof(float));
    return out?0:5;
}
