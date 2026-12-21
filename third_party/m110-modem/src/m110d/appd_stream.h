// MIL-STD-188-110D Appendix D receiver: streaming front end (`m110d_rx --stream`).
//
// Decodes a continuous feed, a WAV on stdin with any number of transmissions in it, and hands
// each transmission to a callback as soon as it is complete. Memory is bounded by one window
// of audio, not by the length of the feed or of a transmission (see "continue").
//
//   input      the WAV header is read once; the data chunk is read to EOF when its length is
//              0 or 0xFFFFFFFF (a streaming writer), else to its length. Samples are read in
//              0.1 s pieces, so a real-time feed is decoded as it arrives.
//   resampler  StreamResampler gives sample for sample what Resampler::run gives on the whole
//              feed (appd_input.h), so a rate that is not a multiple of 2400 Hz is handled as
//              in file mode.
//   search     the preamble detector (AppDRx::detect) runs on each new second of audio plus
//              0.5 s of overlap. A detection counts only when the preamble reads there: a
//              valid down-count and WID checksum. A single-symbol lock below 0.7 also
//              needs a strong fit to the first mini-probe (32 chips alone often match
//              noise). A strong lock without a complete super-frame waits for more input.
//              Between transmissions only those 1.5 s are kept, plus 1.5 s of history before a detection.
//   decode     from 1.5 s before the detection to the newest sample, the file decoder
//              (AppDRx::run) is re-run as audio arrives: every 0.5 s until the preamble is
//              complete, then every max(1 s, 0.2 x segment). The preamble search is confined to
//              the detection (then to the preamble the previous run read), so a later
//              transmission in the segment cannot take the lock.
//   complete   the transmission is emitted when the EOM is decoded; when the signal was lost
//              (no EOM) and 1 s of input has followed the last probe or block used; when the
//              waveform has no payload decoder (K=9) and 1 s has followed the preamble; when
//              the segment reaches max_message_s (emitted as decoded so far, note "cut"); or at
//              the end of the input. Search resumes where the emitted transmission ended.
//   continue   D.5.4.4 ends a transmission with the EOM and Appendix D sets no maximum length. A K=7
//              transmission that reaches min(max_message_s, 45 s) with a block decoded is not cut:
//              its decoded bits are kept, the audio before the next interleaver block is dropped, and
//              each later window is decoded from that block boundary (AppDRx::run_anchored) with the
//              grid, carrier and clock the first segment acquired and the tracker state after the
//              last block kept. Windows are decoded every max(1 s, segment/4). The EOM is scanned
//              across window boundaries.
//   unreadable a detection whose preamble gives no valid WID within 9.5 s is dropped.
//
// Peak memory: about 2 kB per second of segment per kHz of the internal rate (input, the copy
// to baseband and its mixer product), so the 45 s first segment at 48 kHz is about 90 MB. A
// continued transmission holds one window and its decoded bits packed eight to a byte, which is the
// message itself (WID 12, 16 kbit/s: 2 kB per second, 36 MB at 18,000 s); nothing else grows.
// Measured at 8 kHz input: 93 MB at 1,445 s of WID 1, 112.5 MB at 1,752 s of WID 12; about 145 MB
// at 18,000 s of WID 12 (extrapolated).
#ifndef M110D_APPD_STREAM_H
#define M110D_APPD_STREAM_H

#include "m110d/appd_input.h"
#include "m110d/appd_rx.h"

#include <cstdio>
#include <cstring>
#include <functional>
#include <string>
#include <vector>

namespace m110d {

// ---------------------------------------------------------------------------------------------
// WAV header and sample reader for a stream.
// ---------------------------------------------------------------------------------------------
struct WavStream {
    FILE* f = nullptr;
    int fs = 0, ch = 0, bits = 0, fmt = 0;
    bool bounded = false;      // data length field is a real length
    uint64_t remaining = 0;    // bytes left in the data chunk when bounded

    bool open(FILE* in, std::string& err) {
        f = in;
        uint8_t h[12];
        if (std::fread(h, 1, 12, f) != 12 || std::memcmp(h, "RIFF", 4) || std::memcmp(h + 8, "WAVE", 4)) {
            err = "not a RIFF/WAVE stream"; return false;
        }
        bool have_fmt = false;
        for (;;) {
            uint8_t c[8];
            if (std::fread(c, 1, 8, f) != 8) { err = "no data chunk"; return false; }
            uint32_t sz = le32(c + 4);
            if (!std::memcmp(c, "data", 4)) {
                if (!have_fmt) { err = "data chunk before fmt chunk"; return false; }
                bool pcm = fmt == 1 && (bits == 16 || bits == 24 || bits == 32);
                bool flt = fmt == 3 && bits == 32;
                if (!(pcm || flt) || ch < 1) { err = "only PCM 16/24/32-bit or float 32-bit supported"; return false; }
                bounded = !(sz == 0 || sz == 0xFFFFFFFFu);
                remaining = sz;
                return true;
            }
            std::vector<uint8_t> b(sz + (sz & 1));
            if (!b.empty() && std::fread(b.data(), 1, b.size(), f) != b.size()) { err = "short chunk"; return false; }
            if (!std::memcmp(c, "fmt ", 4)) {
                if (sz < 16) { err = "short fmt chunk"; return false; }
                fmt = le16(&b[0]); ch = le16(&b[2]); fs = (int)le32(&b[4]); bits = le16(&b[14]);
                if (fmt == 0xFFFE && sz >= 40) fmt = le16(&b[24]);
                have_fmt = true;
            }
        }
    }

    // Up to max_frames samples (channel 0) into out; 0 at the end of the stream.
    size_t read(std::vector<double>& out, size_t max_frames) {
        size_t bps = (size_t)bits / 8, frame = bps * (size_t)ch;
        size_t want = max_frames * frame;
        if (bounded) want = (size_t)std::min<uint64_t>(want, remaining / frame * frame);
        raw_.resize(want);
        size_t got = want ? std::fread(raw_.data(), 1, want, f) : 0;
        if (bounded) remaining -= got;
        size_t n = got / frame;
        out.resize(n);
        for (size_t i = 0; i < n; i++) {
            const uint8_t* p = &raw_[i * frame];
            double v;
            if (fmt == 3) { float x; std::memcpy(&x, p, 4); v = x; }
            else if (bits == 16) v = (int16_t)le16(p) / 32768.0;
            else if (bits == 24) v = (int32_t)((uint32_t)(p[0] << 8 | p[1] << 16 | (uint32_t)p[2] << 24)) / 2147483648.0;
            else v = (int32_t)le32(p) / 2147483648.0;
            out[i] = v;
        }
        // a partial frame at the end of a pipe read is dropped only at EOF (fread fills whole
        // requests until then)
        return n;
    }

private:
    std::vector<uint8_t> raw_;
};

// ---------------------------------------------------------------------------------------------
// Streaming form of Resampler::run: the same sums in the same order, over a moving window.
// ---------------------------------------------------------------------------------------------
struct StreamResampler {
    Resampler rs;
    std::vector<double> x;  // input from absolute index xb
    long long xb = 0, nin = 0, m = 0;

    void push(const double* in, size_t n, std::vector<double>& out) {
        x.insert(x.end(), in, in + n);
        nin += (long long)n;
        emit(false, out);
    }
    void finish(std::vector<double>& out) { emit(true, out); }

private:
    void emit(bool eof, std::vector<double>& out) {
        const long long L = rs.L, M = rs.M, c = (long long)rs.H * L, N = (long long)rs.h.size();
        const long long nout = eof ? (nin * L + M - 1) / M : -1;
        for (;; m++) {
            long long t = m * M + c, i0 = t / L, ph = t - i0 * L;
            if (eof ? m >= nout : i0 >= nin) break;
            double acc = 0;
            for (long long k = ph, i = i0; k < N; k += L, i--)
                if (i >= 0 && i < nin) acc += rs.h[k] * x[(size_t)(i - xb)];
            out.push_back(acc);
        }
        // keep what the next output needs: back to i0 - (N-1)/L
        long long keep = (m * M + c) / L - N / L - 1;
        if (keep > xb) {
            long long d = std::min<long long>(keep - xb, (long long)x.size());
            x.erase(x.begin(), x.begin() + d);
            xb += d;
        }
    }
};

// ---------------------------------------------------------------------------------------------
// Segmenter and decoder.
// ---------------------------------------------------------------------------------------------
class StreamRx {
public:
    // seg0: absolute sample index of the decoded segment's first sample; note: "" or "cut".
    using Emit = std::function<void(const RxResult&, long long seg0, int fs, const std::string& note)>;

    StreamRx(RxOptions o, int fs, double max_message_s, Emit emit) : opt_(o), fs_(fs), emit_(std::move(emit)) {
        auto s = [&](double sec) { return (long long)(sec * fs_); };
        hop_ = s(1.0); overlap_ = s(0.5); hist_ = s(1.5); max_pre_ = s(8.0); guard_ = s(1.0);
        sf_ = s(0.25); max_len_ = s(max_message_s);
        cont_at_ = std::min(max_len_, s(45.0));
        cont_hop_ = std::max(hop_, cont_at_ / 4);
    }

    void push(const std::vector<double>& x) {
        buf_.insert(buf_.end(), x.begin(), x.end());
        process(false);
    }
    void finish() { process(true); }

    size_t buffered() const { return buf_.size(); }

private:
    RxOptions opt_;
    int fs_;
    Emit emit_;
    long long hop_, overlap_, hist_, max_pre_, guard_, sf_, max_len_, cont_at_, cont_hop_;

    std::vector<double> buf_;  // samples from absolute index b0_
    long long b0_ = 0;
    bool decoding_ = false;
    long long scan_ = 0;   // detector has looked at everything before this
    long long floor_ = 0;  // end of the last transmission handed out; segments start at or after it
    long long t_det_ = 0, seg0_ = 0, next_try_ = 0;
    long long wait_until_ = 0;  // a lock not yet complete: search again from here
    bool pre_known_ = false;
    long long pre_lo_ = 0, pre_hi_ = 0;

    long long end() const { return b0_ + (long long)buf_.size(); }

    // Verbose diagnostics only. Count each sample once, outside the overlapping
    // detector windows. Never promote an energy excursion to a decode attempt.
    long long observed_ = 0, active_ = 0, quiet_ = 0;
    double energy_ = 0, noise_ = 1e-7;
    int failed_ = 0;
    RxResult rejected_;

    double energy(long long first, long long last) const {
        double sum = 0;
        for (long long i = first; i < last; ++i) {
            double x = buf_[i - b0_];
            sum += x * x;
        }
        return sum;
    }

    void failure(const RxResult& r, double power, long long first, long long last) {
        const char* reason = !r.acquired ? "no-preamble" :
                             r.wid_votes && !r.wid.checksum_ok ? "wrong-wid" : "lost-sync";
        std::fprintf(stderr, "failed_burst=%d\nend_reason=%s\n", ++failed_, reason);
        std::fprintf(stderr, "stream_start_s=%.6f\nstream_end_s=%.6f\n", double(first) / fs_, double(last) / fs_);
        if (power > 0) std::fprintf(stderr, "input_level_dbfs=%.2f\n", 10 * std::log10(power));
        if (r.acquired) std::fprintf(stderr, "freq_offset_hz=%.2f\n", r.freq_offset_hz);
        if (r.wid_votes)
            std::fprintf(stderr, "wid=%d\ninterleaver=%s\n", r.wid.waveform, interleaver_name(r.wid.interleaver));
        std::fprintf(stderr, "\n");
    }

    void reset_activity(long long next) {
        observed_ = next;
        active_ = quiet_ = 0;
        energy_ = 0;
        rejected_ = {};
    }

    void observe(long long until, bool eof) {
        // 100 ms RMS windows, 10 dB above background, 300 ms release.
        const long long step = fs_ / 10;
        while (observed_ + step <= until || (eof && observed_ < until)) {
            long long n = std::min(step, until - observed_);
            double sum = energy(observed_, observed_ + n);
            observed_ += n;
            double power = sum / n;
            // The stream may open on steady receiver noise above the initial
            // floor. A sustained background followed by a step up establishes
            // the local floor without needing digital silence between bursts.
            if (active_ >= fs_ && power > 10 * energy_ / active_) {
                noise_ = energy_ / active_;
                active_ = 0;
                energy_ = 0;
            }
            if (power > 10 * noise_) {
                active_ += n;
                energy_ += sum;
                quiet_ = 0;
            } else {
                noise_ = std::max(1e-10, 0.8 * noise_ + 0.2 * power);
                quiet_ += n;
            }
            if (quiet_ >= 3 * step && active_) {
                if (active_ >= 2 * step || rejected_.acquired) failure(rejected_, energy_ / active_,
                    observed_ - quiet_ - active_, observed_ - quiet_);
                reset_activity(observed_);
            }
        }
        if (eof && (active_ >= 2 * step || rejected_.acquired)) {
            failure(rejected_, active_ ? energy_ / active_ : 0,
                    observed_ - quiet_ - active_, observed_ - quiet_);
            reset_activity(observed_);
        }
    }

    // -----------------------------------------------------------------------------------------
    // Continuation. A transmission that reaches cont_at_ is not re-decoded from its start any
    // more: the blocks decoded so far are kept (information bits only), and each later window
    // starts at the next interleaver block boundary, from the symbol grid, carrier and clock the
    // first segment acquired (AppDRx::run_anchored) and the tracker state after the last block
    // kept (WID 1-13: TrackInit; WID 0: WalshCarry). Memory holds one window and the packed bits.
    // -----------------------------------------------------------------------------------------
    struct Cont {
        bool on = false;
        RxResult head;             // result of the first segment: preamble fields, WID
        AppDRx::Anchor a;          // t0 relative to O (= seg0_), data_start_sym of block 0
        long long O = 0;
        long Sb = 0;               // symbols per interleaver block
        int Nin = 0, F = 0, K = 0; // information bits per block, frames per block, probe length
        bool walsh = false;
        long long blocks = 0;
        long next_sym = 0;         // first symbol of the next window (block boundary)
        int pend = 0;              // WID 0: blocks decoded but held back (WalshCarry::pending), before next_sym
        // The decoded bits, packed MSB first: one bit each, so the message is held at its own size
        // (the highest rate x the transmission's length is the only part of memory that grows).
        std::vector<uint8_t> packed;
        long long nbits = 0;
        uint32_t sh = 0;           // last 32 bits, for the EOM scan across windows
        long long eom_bit = -1;
        TrackInit ti;
        WalshCarry wc;
        // Whole-transmission figures, accumulated over the windows (accumulate())
        double agree = 0, quality = 0;  // sums over blocks
        std::vector<int> boundary;      // frames followed by the shifted probe, from the first block
        int alt = 0;                    // WID 0: blocks whose last symbol matched the alternate set
        bool eq_used = false;
        std::vector<int> eq_taps;       // union of the CIR supports of the windows
        double eq_snr_sum = 0;          // dB, weighted by blocks
        long long eq_w = 0;
        QamStats qam;
        double pow_sum = 0;             // input level (-v): energy and samples from the preamble on
        long long pow_n = 0, acc_to = 0;
    } c_;

    double cont_sample(long sym) const {  // absolute sample index of a symbol position
        const int sps = fs_ / (int)kSymbolRate;
        return (double)(c_.O + c_.a.t0) + c_.a.t0f + (double)sym * sps * c_.a.rate;
    }

    void append_bits(const uint8_t* b, long long n) {
        for (long long i = 0; i < n; i++) {
            if ((c_.nbits & 7) == 0) c_.packed.push_back(0);
            c_.packed.back() |= (uint8_t)(b[i] << (7 - (c_.nbits & 7)));
            c_.sh = (c_.sh << 1) | b[i];
            if (++c_.nbits >= 32 && c_.eom_bit < 0 && c_.sh == kEOM) c_.eom_bit = c_.nbits - 32;  // D.5.4.5.1
        }
    }

    // Add one window's (or the first segment's) figures; its n blocks are the blocks before.. +n.
    void accumulate(const RxResult& r, long long n, long long before) {
        c_.agree += r.reencode_agree * n;
        c_.quality += r.probe_quality * n;
        for (int f : r.boundary_frames)
            if (f < n * c_.F) c_.boundary.push_back((int)(before * c_.F + f));
        if (r.walsh_alt_blocks > 0) c_.alt += r.walsh_alt_blocks;
        if (r.eq_used) {
            c_.eq_used = true;
            c_.eq_taps.insert(c_.eq_taps.end(), r.eq_taps.begin(), r.eq_taps.end());
            std::sort(c_.eq_taps.begin(), c_.eq_taps.end());
            c_.eq_taps.erase(std::unique(c_.eq_taps.begin(), c_.eq_taps.end()), c_.eq_taps.end());
            c_.eq_snr_sum += r.eq_snr_db * n;
            c_.eq_w += n;
        }
        const QamStats& q = r.qam;
        c_.qam.symbols += q.symbols; c_.qam.err2 += q.err2; c_.qam.sig2 += q.sig2;
        c_.qam.scale_sum += q.scale_sum; c_.qam.frames += q.frames;
        if (c_.qam.hits.size() < q.hits.size()) { c_.qam.hits.resize(q.hits.size(), 0); c_.qam.max_err.resize(q.hits.size(), 0.0); }
        for (size_t i = 0; i < q.hits.size(); i++) {
            c_.qam.hits[i] += q.hits[i];
            c_.qam.max_err[i] = std::max(c_.qam.max_err[i], q.max_err[i]);
        }
    }

    // Input level (-v): energy from the preamble to the end, counted as the buffer is trimmed.
    void pow_to(long long to) {
        to = std::min(to, end());
        if (!opt_.verbose || to <= c_.acc_to) return;
        c_.pow_sum += energy(c_.acc_to, to);
        c_.pow_n += to - c_.acc_to;
        c_.acc_to = to;
    }
    void cont_trim(long long from) {
        from = std::max(from, b0_);
        pow_to(from);
        trim(from);
    }

    bool enter_cont(const RxResult& r, const AppDRx& rx) {
        if (!(r.acquired && r.wid.checksum_ok && r.payload_attempted && r.end_by_input && !r.eom) ||
            r.blocks_decoded < 1 || r.wid.constraint != 7)
            return false;
        const WaveformParams* wp = waveform_params(r.wid.waveform);
        const InterleaverParams* ip = interleaver_params(r.wid.waveform, r.wid.interleaver);
        if (!wp || !ip) return false;
        Cont c;
        c.walsh = r.wid.waveform == 0;
        c.Nin = ip->input_bits;
        c.F = ip->frames;
        c.K = wp->K;
        c.Sb = c.walsh ? (long)(ip->bits / 2) * kWalshLen : (long)ip->frames * (wp->U + wp->K);
        const long long n = r.blocks_decoded;
        if ((long long)r.bits.size() != n * c.Nin) return false;
        c.a = rx.anchor();
        c.O = seg0_;
        c.head = r;
        c.head.bits.clear(); c.head.track.clear(); c.head.bytes.clear(); c.head.boundary_frames.clear();
        c.head.qam = QamStats(); c.head.eq_taps.clear();
        if (c.walsh) {
            if (!r.walsh_carry.valid) return false;
            c.wc = r.walsh_carry;
            c.next_sym = c.wc.pos;
            c.pend = (int)(c.wc.pending.size() / (size_t)c.Nin);
        } else {
            if ((long long)r.track.size() <= n * c.F) return false;
            const auto& t = r.track[(size_t)(n * c.F)];
            c.ti = {true, t[0], t[1], t[2], t[3]};
            c.next_sym = (long)(c.a.data_start_sym + n * c.Sb);
        }
        c.on = true;
        c_ = std::move(c);
        append_bits(r.bits.data(), (long long)r.bits.size());
        c_.blocks = n;
        accumulate(r, n, 0);
        if (opt_.verbose) {
            c_.acc_to = std::max(seg0_, seg0_ + (long long)r.preamble_start_sample);
            std::fprintf(stderr, "stream: continuing at %.2f s, %lld blocks kept\n", (double)end() / fs_, n);
        }
        next_try_ = end() + cont_hop_;
        cont_trim((long long)cont_sample(c_.next_sym) - fs_ / 5);
        return true;
    }

    // Emit the continued transmission. eom_bit >= 0: the EOM starts at that bit.
    void finish_cont(long long eom_bit, long end_sym, bool by_input) {
        RxResult o = c_.head;
        const long long nb = eom_bit >= 0 ? eom_bit : c_.nbits;
        o.bytes = std::move(c_.packed);
        o.bytes.resize((size_t)(nb / 8));
        o.eom = eom_bit >= 0;
        o.eom_bit = (long)eom_bit;
        o.blocks_decoded = (int)(eom_bit >= 0 ? (eom_bit + 31) / c_.Nin + 1 : c_.blocks);
        o.end_by_input = by_input;
        o.end_sym = end_sym;
        o.end_sample = cont_sample(end_sym) - (double)c_.O;
        o.reencode_agree = c_.blocks ? c_.agree / c_.blocks : 0;
        o.probe_quality = c_.blocks ? c_.quality / c_.blocks : 0;
        for (int f : c_.boundary)
            if (eom_bit < 0 || f < o.blocks_decoded * c_.F) o.boundary_frames.push_back(f);
        o.walsh_alt_blocks = c_.walsh ? c_.alt : -1;
        o.eq_used = c_.eq_used;
        o.eq_taps = c_.eq_taps;
        o.eq_snr_db = c_.eq_w ? c_.eq_snr_sum / c_.eq_w : 0;
        o.qam = c_.qam;
        o.payload_skip_reason.clear();
        const long long stop = c_.O + (long long)o.end_sample;
        if (opt_.verbose) {
            pow_to(stop);
            o.input_power = c_.pow_n ? c_.pow_sum / c_.pow_n : 0;
            o.end_reason = o.eom ? "eom" : by_input ? "input-ended" : "lost-sync";
        }
        emit_(o, c_.O, fs_, "");
        c_ = Cont();
        decoding_ = false;
        floor_ = scan_ = std::min(std::max(stop, t_det_ + sf_), end());
        if (opt_.verbose) reset_activity(floor_);
        trim(floor_);
    }

    void cont_attempt(bool eof) {
        const long long p = (long long)cont_sample(c_.next_sym);
        const long long w0 = std::max(b0_, p - fs_ / 5);
        cont_trim(w0);  // the window is the buffer itself
        AppDRx::Anchor wa = c_.a;
        wa.t0 = (long)(c_.O + c_.a.t0 - w0);
        wa.data_start_sym = c_.next_sym;
        RxOptions o = opt_;
        o.verbose = false;
        AppDRx rx(o);
        RxResult r = rx.run_anchored(buf_, fs_, wa, c_.head.wid, (size_t)(w0 - c_.O), c_.ti, c_.walsh ? &c_.wc : nullptr);
        const long long n = r.payload_attempted ? r.blocks_decoded : 0;
        if (opt_.verbose)
            std::fprintf(stderr, "stream: window %.2f-%.2f s blocks %lld eom %d by_input %d kept %lld held %zu\n",
                         (double)w0 / fs_, (double)end() / fs_, n, r.eom, r.end_by_input, c_.blocks,
                         r.walsh_carry.pending.size() / (size_t)c_.Nin);
        const long start_sym = c_.next_sym;
        const int pend0 = c_.pend;
        const long long before = c_.blocks;
        if (n > 0 && (long long)r.bits.size() >= n * c_.Nin) {
            if (c_.walsh) {
                c_.wc = r.walsh_carry;
                c_.next_sym = c_.wc.pos;
                c_.pend = (int)(c_.wc.pending.size() / (size_t)c_.Nin);
            } else if ((long long)r.track.size() > n * c_.F) {
                const auto& t = r.track[(size_t)(n * c_.F)];
                c_.ti = {true, t[0], t[1], t[2], t[3]};
                c_.next_sym = (long)(start_sym + n * c_.Sb);
            } else {  // cannot happen: a complete block has its closing probe
                finish_cont(-1, start_sym, false);
                return;
            }
            append_bits(r.bits.data(), n * c_.Nin);
            accumulate(r, n, before);
            c_.blocks += n;
        }
        // D.5.4.5.1: the 32-bit EOM, scanned across the window boundary too
        if (c_.eom_bit >= 0) {
            // block of this window holding the last EOM bit; a held-back WID 0 block sits before start_sym
            const long long b = (c_.eom_bit + 31) / c_.Nin - before;
            const long end_sym = (long)(start_sym + (b + 1 - pend0) * c_.Sb + (c_.walsh ? 0 : c_.K));
            finish_cont(c_.eom_bit, end_sym, false);
            return;
        }
        const long long es = w0 + (long long)r.end_sample;
        if (eof || (!r.end_by_input && end() - es >= guard_)) {
            // WID 0 with nothing accepted: the decoder's end is after the held-back block
            const long lost = !r.payload_attempted ? start_sym
                            : (c_.walsh && n == 0) ? (long)(start_sym - pend0 * c_.Sb) : (long)r.end_sym;
            finish_cont(-1, lost, eof && r.end_by_input);
            return;
        }
        // keep the audio from the next block boundary on
        cont_trim((long long)cont_sample(c_.next_sym) - fs_ / 5);
        next_try_ = end() + cont_hop_;
    }

    void trim(long long from) {
        if (from <= b0_) return;
        long long d = std::min<long long>(from - b0_, (long long)buf_.size());
        buf_.erase(buf_.begin(), buf_.begin() + d);
        b0_ += d;
    }

    void process(bool eof) {
        for (;;) {
            if (!decoding_) {
                if (!((end() - scan_ >= hop_ && end() >= wait_until_) || (eof && end() > scan_))) return;
                long long w0 = std::max({b0_, floor_, scan_ - overlap_});
                std::vector<double> win(buf_.begin() + (w0 - b0_), buf_.end());
                long t = -1;
                double m = 0;
                int st = 0;
                if ((long long)win.size() > sf_) {
                    AppDRx d(opt_);
                    st = d.detect(win, fs_, t, m, 0.7, opt_.verbose ? &rejected_ : nullptr);
                }
                if (opt_.verbose)
                    std::fprintf(stderr, "stream: search %.2f-%.2f s metric %.3f status %d\n", (double)w0 / fs_,
                                 (double)end() / fs_, m, st);
                if (st == 2 && !eof) {  // lock near the end of the window: look again with more input
                    wait_until_ = w0 + t + sf_ + fs_ / 5;
                    return;
                }
                if (st == 1) {
                    t_det_ = w0 + t;
                    if (opt_.verbose) observe(t_det_, false);
                    seg0_ = std::max({b0_, floor_, t_det_ - hist_});
                    trim(seg0_);
                    decoding_ = true;
                    pre_known_ = false;
                    next_try_ = t_det_ + sf_ + sf_ / 4;
                    continue;
                }
                scan_ = end();
                if (opt_.verbose) observe(eof ? end() : end() - overlap_, eof);
                trim(end() - overlap_ - hist_);
                continue;
            }
            if (!eof && end() < next_try_) return;
            attempt(eof);
        }
    }

    void attempt(bool eof) {
        if (c_.on) { cont_attempt(eof); return; }
        RxOptions o = opt_;
        o.verbose = false;
        if (pre_known_) { o.acq_lo = pre_lo_ - seg0_; o.acq_hi = pre_hi_ - seg0_; }
        else { o.acq_lo = 0; o.acq_hi = t_det_ - seg0_ + max_pre_; }
        AppDRx rx(o);
        RxResult r = rx.run(buf_, fs_);  // buf_ starts at seg0_ while decoding
        const long long len = end() - seg0_;
        const bool ok = r.acquired && !r.counts.empty() && r.wid.checksum_ok;
        const bool cut = len >= max_len_;
        if (opt_.verbose)
            std::fprintf(stderr, "stream: decode %.2f-%.2f s ok %d wid %d blocks %d eom %d end %.2f s by_input %d\n",
                         (double)seg0_ / fs_, (double)end() / fs_, ok, r.wid.waveform, r.blocks_decoded, r.eom,
                         r.end_sample >= 0 ? (double)seg0_ / fs_ + r.end_sample / fs_ : -1.0, r.end_by_input);
        if (!ok) {
            if (eof || cut || end() - t_det_ > max_pre_ + guard_) {
                if (opt_.verbose) std::fprintf(stderr, "stream: detection at %.2f s dropped\n", (double)t_det_ / fs_);
                if (opt_.verbose) {
                    failure(r, energy(t_det_, end()) / (end() - t_det_), t_det_, end());
                    reset_activity(end());
                }
                floor_ = scan_ = end();
                decoding_ = false;
                trim(end() - overlap_ - hist_);
            } else {
                next_try_ = end() + fs_ / 2;
            }
            return;
        }
        const long long ds = seg0_ + (long long)r.data_start_sample;
        const long long es = seg0_ + (long long)r.end_sample;
        if (!pre_known_ && end() > ds + fs_ / 10) {
            pre_known_ = true;
            pre_lo_ = std::max(seg0_, seg0_ + (long long)r.preamble_start_sample - fs_ / 10);
            pre_hi_ = ds;
        }
        if (len >= cont_at_ && !eof && !r.eom && r.end_by_input && enter_cont(r, rx)) return;
        bool done = eof || cut || r.eom;
        if (r.payload_attempted) done = done || (!r.end_by_input && end() - es >= guard_);
        else done = done || end() >= ds + guard_;
        if (!done) {
            long long gap = pre_known_ ? std::max<long long>(fs_, len / 5) : fs_ / 2;
            next_try_ = end() + gap;
            return;
        }
        if (opt_.verbose) {
            const long long first = std::max(seg0_, seg0_ + (long long)r.preamble_start_sample);
            const long long last = std::min(end(), std::max(ds, es));
            const double sum = energy(first, last);
            if (sum > 0) r.input_power = sum / (last - first);
            r.end_reason = r.eom ? "eom" : cut ? "cut" : !r.count_parity_ok ? "bad-count" :
                           !r.payload_attempted ? "unsupported-mode" :
                           r.end_by_input ? "input-ended" : "lost-sync";
        }
        emit_(r, seg0_, fs_, cut && !r.eom ? "cut" : "");
        long long stop = r.payload_attempted ? es : ds;
        if (cut && !r.eom) stop = end();
        floor_ = scan_ = std::min(std::max(stop, t_det_ + sf_), end());
        if (opt_.verbose) reset_activity(floor_);
        decoding_ = false;
        trim(floor_);
    }
};

}  // namespace m110d

#endif
