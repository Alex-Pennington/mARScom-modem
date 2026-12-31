// SPDX-License-Identifier: GPL-3.0-or-later
// Test-only methods inside a temporary copy of AppDRx.
    RxResult cw04_acquire(const std::vector<double>& audio) {
        RxResult r;
        fs_ = 9600;
        sps_ = fs_ / (int)kSymbolRate;
        y_ = to_baseband(audio, fs_, sps_);
        if (!acquire_and_read(r) || !r.wid.checksum_ok || r.wid.waveform != 0 ||
                r.wid.interleaver != 1 || r.wid.constraint != 7) std::abort();
        r.data_start_sample = spos((double)data_start_sym_);
        r.end_sym = data_start_sym_;
        return r;
    }

    void cw04_decode(RxResult r, const AppDRx& buffer, int state, int sample_id) const {
        if (buffer.y_.size() != y_.size() || r.payload_attempted) std::abort();
        const int delay = recovery_path_delay();
        auto view = *this;
        view.y_ = buffer.y_;
        decode_walsh({[&view](double n, double tau) { return view.sample(n, tau); },
                      data_start_sym_, h_last_, (long)(((double)y_.size()-spos(0))/(sps_*rate_)),
                      sps_, false, [delay] { return delay; }, rate_}, r);
        if (!r.payload_attempted) std::abort();
        std::printf("%d %d %d %d %d %d %d %d %d %.6f %d %d %ld %d %.9f %.9f ", state, sample_id,
                    int(r.acquired), int(r.wid.checksum_ok), int(r.wid.waveform),
                    int(r.wid.interleaver), r.wid.constraint, r.wid_votes,
                    int(r.count_parity_ok), r.data_start_sample, delay, int(r.eom),
                    long(r.eom_bit), r.blocks_decoded, fo_, rate_);
        for (unsigned char b : r.bytes) std::printf("%02x", b);
        std::puts("");
    }
