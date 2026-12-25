/**
 * @file modem_config.h
 * @brief Configuration structures for M110A Modem API
 */

#ifndef M110A_API_MODEM_CONFIG_H
#define M110A_API_MODEM_CONFIG_H

#include "modem_types.h"

namespace m110a {
namespace api {

/// The TX and RX run a whole number of samples per 2400 Bd symbol; of the rates
/// they were written for, only 48 kHz gives one (8 kHz gives 3.33, and the symbol
/// clock would run at 8000 / 3 = 2667 Bd).
inline constexpr const char* SAMPLE_RATE_RULE =
    "Sample rate must be 48000 Hz (a whole number of samples per 2400 Bd symbol)";

// ============================================================
// TX Configuration
// ============================================================

/**
 * Transmitter configuration
 */
struct TxConfig {
    /// Operating mode (required for TX)
    Mode mode = Mode::M2400_SHORT;
    
    /// Output sample rate in Hz
    float sample_rate = SAMPLE_RATE_DEFAULT;
    
    /// Carrier frequency in Hz
    float carrier_freq = CARRIER_FREQ_DEFAULT;
    
    /// Output amplitude (0.0 to 1.0): the carrier peak of a unit 8PSK symbol, so the
    /// signal RMS is amplitude / sqrt(2) with or without pulse shaping. RRC pulses
    /// peak higher than that (about 1.5 x amplitude).
    /// Default 0.32 matches MS-DMT reference output levels (~7000 RMS)
    float amplitude = 0.32f;
    
    /// Add preamble to transmission
    bool include_preamble = true;
    
    /// End the message with the EOM 4B65A5B2 and the 144-bit flush (false: no EOM)
    bool include_eom = true;
    
    /// Root-raised-cosine pulses (alpha 0.35), matched to the receiver's SRRC filter.
    /// false sends rectangular pulses, which leave ISI after any matched receiver and
    /// cost 4800S about 12 dB (docs/TX_CHAIN.md, Measured performance)
    bool use_pulse_shaping = true;
    
    /// Add calibration burst for Brain Modem compatibility
    /// Brain TX starts with: 2 symbols burst + 8 symbols silence + ramp into preamble
    /// This allows AGC settling and carrier lock for receivers
    bool include_leading_symbols = true;
    
    /// Soft ramp-up duration in milliseconds (0 = disabled)
    /// Note: Brain TX uses calibration burst instead of soft ramp, so default is 0
    float soft_ramp_ms = 0.0f;

    /// 600S, 1200S and 2400S: send the coded bits without interleaving (zero interleave, 110C
    /// 5.3.2.3.4), under the short interleaver's D1/D2 and block. The receiver tells the two apart
    /// from the first block (M110ACodec::select_zero_interleave).
    bool zero_interleave = false;
    
    /**
     * Validate configuration
     * @return OK if valid, error code otherwise
     */
    Result<void> validate() const {
        if (mode == Mode::AUTO) {
            return Error(ErrorCode::INVALID_MODE, "AUTO mode not valid for TX");
        }
        if (sample_rate != 48000.0f) {
            return Error(ErrorCode::INVALID_SAMPLE_RATE, SAMPLE_RATE_RULE);
        }
        if (carrier_freq < 500.0f || carrier_freq > 3000.0f) {
            return Error(ErrorCode::INVALID_CARRIER_FREQ,
                        "Carrier frequency must be 500-3000 Hz");
        }
        if (amplitude < 0.0f || amplitude > 1.0f) {
            return Error(ErrorCode::INVALID_CONFIG, "Amplitude must be 0.0-1.0");
        }
        return Result<void>();
    }
    
    /**
     * Create default config for a mode
     */
    static TxConfig for_mode(Mode m) {
        TxConfig cfg;
        cfg.mode = m;
        return cfg;
    }
};

// ============================================================
// RX Configuration  
// ============================================================

/**
 * A D1/D2 read of the same preamble made before the decoder's (m110_lan's burst finder), for
 * a streaming AUTO decode. Where it differs from the decoder's own read of the frame it found,
 * the decoder scores both pairs with its own correlator on the preamble frames from there to
 * the end of the preamble (docs/110d-appa-lan.md, "Which read names the mode").
 */
struct PreambleRead {
    Mode mode = Mode::AUTO;  ///< the mode the pair names; AUTO: no read
    int d1 = -1;
    int d2 = -1;
    size_t sample = 0;       ///< input sample (from start()) of the first frame read
};

/**
 * Receiver configuration
 */
struct RxConfig {
    /// Operating mode (AUTO for auto-detection)
    Mode mode = Mode::AUTO;

    /// The caller's own read of the preamble (streaming AUTO decode; decode() ignores it)
    PreambleRead heard;
    
    /// Input sample rate in Hz
    float sample_rate = SAMPLE_RATE_DEFAULT;
    
    /// Expected carrier frequency in Hz
    float carrier_freq = CARRIER_FREQ_DEFAULT;
    
    /// Carrier frequency search range (+/- Hz)
    // AFC search range (Hz) - searches from -range to +range
    // Default: ±10 Hz with two-stage AFC (FFT coarse + preamble fine)
    // Note: Preamble-only AFC limited to ~±2 Hz (see use_fft_coarse_afc)
    float freq_search_range = 10.0f;
    
    /// Enable two-stage AFC (coarse + preamble fine)
    // When true: coarse estimate from the common preamble's block-to-block
    //            phase step over three offset hypotheses (sync/preamble_acq.h,
    //            ±87.5 Hz), then preamble search ±fine_search_range around it
    // When false: Uses legacy preamble-only AFC (±2 Hz practical limit)
    bool use_fft_coarse_afc = true;
    
    /// Largest coarse AFC estimate accepted (Hz)
    // Only used when use_fft_coarse_afc = true. Default ±80 Hz: margin
    // beyond the ±75 Hz offset MIL-STD-188-110D tests at (C.6.3, D.6.4),
    // which covers SSB tuning error and an SDR's clock error.
    float coarse_search_range = 80.0f;
    
    /// Fine AFC search range (Hz) - preamble correlation around coarse estimate
    // Only used when use_fft_coarse_afc = true
    // Default: ±2.5 Hz (preamble correlation works reliably within this range)
    float fine_search_range = 2.5f;
    
    /// Equalizer algorithm
    Equalizer equalizer = Equalizer::DFE;

    /// With Equalizer::MMSE: 600S, 1200S and 2400S take the MMSE turbo equaliser, as the long
    /// interleaver modes do. false: they take the DFE
    bool mmse_short = true;

    /// With Equalizer::MMSE: 150S and 300S take the MMSE turbo equaliser, and the block form's
    /// guard of a mode with symbol repetition (150 and 300 bps) is 48 trellis steps after the
    /// repeats are combined. false: 150S and 300S take the DFE, and the guard is 96 coded-bit
    /// LLRs before combining (m110a::mmse::Options::repeat_guard)
    bool mmse_repeat = true;

    /// The short-interleaver modes the MMSE turbo equaliser reads take its cheaper form
    /// (m110a::mmse::Options::cheaper; docs/m110a-mmse-stream.md, Cost). false: the earlier form,
    /// which the long-interleaver modes keep either way
    bool mmse_cheaper = true;

    /// 600S, 1200S and 2400S under the MMSE turbo equaliser, decode() only: the span the start of the
    /// record gives holds at least the 14 taps either side of the cursor that the streaming
    /// receiver's block form always keeps (m110a::mmse::Options::whole_min_span). false, the
    /// default: 600S and 1200S take the span as the start of the record gives it, and 2400S
    /// follows mmse_2400s_wide. The streaming receiver's blocks are the same either way; its
    /// whole-record fallback follows this. Off for 600S and 1200S: on the 2-path 2 ms 1 Hz channel
    /// of the standard's performance table their bit error rate is the same with it, and the gate
    /// then accepts more messages with wrong bytes (docs/m110a-poor-channel.md, Span and passes
    /// of 600S, 1200S and 2400S)
    bool mmse_short_wide = false;

    /// 2400S under the MMSE turbo equaliser, decode() only: the wide span of mmse_short_wide for
    /// this mode alone. On by default: on the 2-path 2 ms 1 Hz channel at 18 dB and over, 2400S
    /// decoded whole has fewer bit errors with it and the gate accepts fewer wrong messages
    /// (docs/m110a-poor-channel.md, The standard's channel). false: 2400S follows mmse_short_wide
    bool mmse_2400s_wide = true;

    /// 600S, 1200S and 2400S under the MMSE turbo equaliser, decode() and the stream: six equalise
    /// and decode passes. false: four, as every other mode takes. With RxConfig::mmse_budget the
    /// streaming receiver takes four where six cost this host more than the budget
    /// (StreamSync::mmse_passes)
    bool mmse_short_six = true;

    /// The streaming receiver with Equalizer::MMSE, on a host that cannot keep up with the turbo
    /// equaliser: the most it may cost, in seconds of computing per second of signal, for a burst
    /// to be read with it. The cost is this host's own, measured (ModemRX::mmse_stream_cost). A
    /// short-interleaver burst whose mode costs more is read with the DFE from its first symbol
    /// to its last (600S, 1200S and 2400S with mmse_short_six: with four passes where those are
    /// within the budget, else with the DFE): the choice is made once, when the preamble has named
    /// the mode, and StreamSync reports it (docs/m110a-mmse-stream.md, Budget). With a positive budget the
    /// equaliser that reads a burst follows the host's speed, so two hosts either side of it
    /// deliver differently.
    /// 0: no limit, the default. Negative: no burst takes the turbo equaliser. decode() has no
    /// limit, and no positive budget takes a long-interleaver mode from the turbo equaliser.
    double mmse_budget = 0.0;

    /// One line per event on stderr for a test harness (docs/m110a-mmse-stream.md, Trace). It
    /// changes no decision.
    bool trace = false;
    
    /// Use Normalized LMS (NLMS) for DFE adaptation
    /// NLMS normalizes step size by input power for faster convergence
    /// on time-varying channels. Recommended for fading conditions.
    bool use_nlms = false;
    
    /// Enable adaptive phase tracking (decision-directed PLL)
    bool phase_tracking = true;
    
    /// Enable automatic gain control
    bool agc_enabled = true;
    
    /// Minimum SNR to attempt decode (dB)
    float min_snr_db = 3.0f;
    
    /// Maximum time to wait for signal (seconds, 0 = no timeout)
    float timeout_seconds = 0.0f;
    
    // === RX Improvement Options (v1.1) ===
    
    /// Use SNR-weighted soft demapper for better Viterbi input
    /// Computes proper LLRs based on estimated channel SNR
    /// Default: true (proven improvement in testing)
    bool use_snr_weighted_demapper = true;
    
    /// Use probe-based SNR estimation for soft demapper
    /// If false, assumes fixed SNR of 20 dB
    bool estimate_snr_from_probes = true;
    
    /// Fixed SNR assumption when not estimating (dB)
    /// Only used when estimate_snr_from_probes = false
    float assumed_snr_db = 20.0f;
    
    /**
     * Validate configuration
     */
    Result<void> validate() const {
        if (sample_rate != 48000.0f) {
            return Error(ErrorCode::INVALID_SAMPLE_RATE, SAMPLE_RATE_RULE);
        }
        if (carrier_freq < 500.0f || carrier_freq > 3000.0f) {
            return Error(ErrorCode::INVALID_CARRIER_FREQ,
                        "Carrier frequency must be 500-3000 Hz");
        }
        return Result<void>();
    }
    
    /**
     * Create default config
     */
    static RxConfig defaults() {
        return RxConfig();
    }
    
    /**
     * Create config for specific mode (no auto-detect)
     */
    static RxConfig for_mode(Mode m) {
        RxConfig cfg;
        cfg.mode = m;
        return cfg;
    }
};

// ============================================================
// Builder Pattern for Complex Configuration
// ============================================================

/**
 * Fluent builder for TxConfig
 */
class TxConfigBuilder {
public:
    TxConfigBuilder& mode(Mode m) { cfg_.mode = m; return *this; }
    TxConfigBuilder& sample_rate(float sr) { cfg_.sample_rate = sr; return *this; }
    TxConfigBuilder& carrier_freq(float cf) { cfg_.carrier_freq = cf; return *this; }
    TxConfigBuilder& amplitude(float a) { cfg_.amplitude = a; return *this; }
    TxConfigBuilder& with_preamble(bool p = true) { cfg_.include_preamble = p; return *this; }
    TxConfigBuilder& with_eom(bool e = true) { cfg_.include_eom = e; return *this; }
    TxConfigBuilder& with_leading_symbols(bool l = true) { cfg_.include_leading_symbols = l; return *this; }
    TxConfigBuilder& soft_ramp(float ms) { cfg_.soft_ramp_ms = ms; return *this; }
    
    Result<TxConfig> build() {
        auto result = cfg_.validate();
        if (!result.ok()) return result.error();
        return cfg_;
    }
    
private:
    TxConfig cfg_;
};

/**
 * Fluent builder for RxConfig
 */
class RxConfigBuilder {
public:
    RxConfigBuilder& mode(Mode m) { cfg_.mode = m; return *this; }
    RxConfigBuilder& sample_rate(float sr) { cfg_.sample_rate = sr; return *this; }
    RxConfigBuilder& carrier_freq(float cf) { cfg_.carrier_freq = cf; return *this; }
    RxConfigBuilder& freq_search(float range) { cfg_.freq_search_range = range; return *this; }
    RxConfigBuilder& equalizer(Equalizer eq) { cfg_.equalizer = eq; return *this; }
    RxConfigBuilder& mmse_short(bool on) { cfg_.mmse_short = on; return *this; }
    RxConfigBuilder& mmse_repeat(bool on) { cfg_.mmse_repeat = on; return *this; }
    RxConfigBuilder& mmse_cheaper(bool on) { cfg_.mmse_cheaper = on; return *this; }
    RxConfigBuilder& mmse_budget(double cost) { cfg_.mmse_budget = cost; return *this; }
    RxConfigBuilder& agc(bool enabled) { cfg_.agc_enabled = enabled; return *this; }
    RxConfigBuilder& min_snr(float db) { cfg_.min_snr_db = db; return *this; }
    RxConfigBuilder& timeout(float seconds) { cfg_.timeout_seconds = seconds; return *this; }
    
    Result<RxConfig> build() {
        auto result = cfg_.validate();
        if (!result.ok()) return result.error();
        return cfg_;
    }
    
private:
    RxConfig cfg_;
};

} // namespace api
} // namespace m110a

#endif // M110A_API_MODEM_CONFIG_H
