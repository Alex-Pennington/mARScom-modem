// SPDX-License-Identifier: GPL-3.0-or-later
// Inside a temporary copy of AppDRx. No labels or decoded truth enter this path.
    static void cw06_fft(std::vector<cplx>& x, bool inverse) {
        const int n = int(x.size());
        if (n < 2 || (n & (n-1))) std::abort();
        for (int i = 1, j = 0; i < n; ++i) {
            int bit = n >> 1;
            while (j & bit) { j ^= bit; bit >>= 1; }
            j ^= bit;
            if (i < j) std::swap(x[i], x[j]);
        }
        for (int size = 2; size <= n; size *= 2) {
            const auto step = std::polar(1., (inverse ? 2. : -2.)*M_PI/size);
            for (int base = 0; base < n; base += size) {
                cplx w = 1.;
                for (int j = base; j < base+size/2; ++j) {
                    const auto a = x[j], b = w*x[j+size/2];
                    x[j] = a+b;
                    x[j+size/2] = a-b;
                    w *= step;
                }
            }
        }
        if (inverse) for (auto& y : x) y /= n;
    }

    static int cw06_filter(std::vector<cplx>& y, int start, int n, int& windows) {
        if (start < 0 || start >= int(y.size()) || (n != 256 && n != 512)) std::abort();
        const int hop = n/2;
        std::vector<double> win(n);
        for (int k = 0; k < n; ++k) win[k] = std::sin(M_PI*(k+.5)/n);
        std::vector<cplx> x(n), result(y.size());
        std::vector<double> power(n/4+1);
        int active = 0;
        windows = 0;
        for (int b = start-hop; b < int(y.size()); b += hop) {
            for (int i = 0; i < n; ++i)
                x[i] = b+i >= 0 && b+i < int(y.size()) ? y[b+i]*win[i] : cplx{};
            cw06_fft(x, false);
            // Complex passband -1200 to +1200 Hz. Only a local five-bin removal.
            for (int k = -n/8; k <= n/8; ++k)
                power[k+n/8] = std::norm(x[(k+n)%n]);
            const auto strongest = std::max_element(power.begin(), power.end());
            const double peak = *strongest;
            const int center = int(strongest-power.begin())-n/8;
            auto med = power.begin()+n/8;
            std::nth_element(power.begin(), med, power.end());
            const bool hit = peak > 16*(*med) && peak > 1.e-20;
            if (b+hop < int(y.size())) {
                ++windows;
                active += int(hit);
            }
            if (hit) for (int j = -2; j <= 2; ++j) x[(center+n+j)%n] = 0.;
            cw06_fft(x, true);
            for (int i = 0; i < n && b+i < int(y.size()); ++i)
                if (b+i >= start) result[b+i] += x[i]*win[i];
        }
        std::copy(result.begin()+start, result.end(), y.begin()+start);
        return active;
    }

    struct Cw06Trial {
        int hits = 0, windows = 0;
        RxResult decoded;
    };

    bool cw06_retry(const RxResult& stock, Cw06Trial (&arms)[2]) {
        if (fs_ != 9600 || stock.eom || !stock.payload_attempted || stock.bytes.size() < 10 ||
            stock.data_start_sample < 0 || stock.data_start_sample >= double(y_.size()) ||
            !cw02_confirm(stock)) return false;
        const int delay = recovery_path_delay();
        for (int i = 0; i < 2; ++i) {
            auto& a = arms[i];
            auto view = *this;
            a.hits = cw06_filter(view.y_, int(std::floor(stock.data_start_sample)), 256 << i, a.windows);
            if (!a.windows || 2*a.hits < a.windows) continue;
            auto& r = a.decoded;
            r.wid = stock.wid;
            r.end_sym = data_start_sym_;
            cw06_arm = i+1;
            decode_walsh({[&view](double n, double tau) { return view.sample(n, tau); },
                          data_start_sym_, h_last_, (long)(((double)y_.size()-spos(0))/(sps_*rate_)),
                          sps_, false, [delay] { return delay; }, rate_}, r);
        }
        const auto& a = arms[0].decoded;
        const auto& b = arms[1].decoded;
        if (!a.eom || !b.eom || a.bytes.empty() || a.eom_bit != b.eom_bit ||
            a.eom_bit != 8*long(a.bytes.size()) || a.bytes != b.bytes) return false;
        const auto common = std::min(stock.bytes.size(), a.bytes.size());
        return std::equal(stock.bytes.begin(), stock.bytes.begin()+common, a.bytes.begin());
    }
