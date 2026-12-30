// SPDX-License-Identifier: GPL-3.0-or-later
// Test-only insertion after recovery and before the original weak block gate.
if (flat604 && nsym == 40 && ip->input_bits == 40 && !weak_block &&
    pending.empty() && !(bq < 0.32 && alt_wins) && v != refined) {
    auto replay604 = [&](const auto& v, const auto& corr) {
        std::vector<double> coded(nbits), s1, s2;
        /* RESCORE */
        return refined;
    };
    std::vector<std::vector<int>> shared604;
    int visits604 = 0;
    walsh_visit_paths(origX604, origY604, code, [&](const auto& training) {
        ++visits604;
        auto a = replay604(training, corr);
        if (a == replay604(training, raw604) &&
            std::find(shared604.begin(), shared604.end(), a) == shared604.end())
            shared604.push_back(a);
    });
    if (visits604 != 1536) throw std::logic_error("training count");
    auto values604 = [&](const auto& v, const auto& z) {
        /* LABELS */
        auto at = [&](int i, int o) {
            int d = 2 * interleaved[2*i] + interleaved[2*i+1];
            return z[i][4*o+d];
        };
        double fit = 0, phase = 0;
        constexpr double weights[] = {0,.23775756447553964,.1855305874702507,
            .27798144489776705,0,.2535975426350626,.04513286052137999,0};
        for (int i = 0; i < 40; ++i) for (int o = 0; o < NF; ++o) {
            if (!used[i][o]) continue;
            cplx sum = 0;
            double total = 0;
            for (int j = std::max(0, i-8); j <= std::min(39, i+8); ++j) {
                if ((j-i)%4 == 0) continue;
                double weight = 9-std::abs(j-i);
                sum += weight*at(j,o);
                total += weight;
            }
            cplx g = sum/total;
            fit += 2*std::real(at(i,o)*std::conj(g))-std::norm(g);
        }
        for (int k = 1; k <= 8; ++k) {
            cplx sum = 0;
            int count = 0;
            for (int i = k; i < 40; ++i) for (int o = 0; o < NF; ++o) {
                if (!used[i][o] || !used[i-k][o]) continue;
                cplx a = at(i,o), b = at(i-k,o);
                if (!std::abs(a) || !std::abs(b)) return std::array<double,2>{fit,NAN};
                sum += (a/std::abs(a))*std::conj(b/std::abs(b));
                ++count;
            }
            if (!count) return std::array<double,2>{fit,NAN};
            phase += weights[k-1]*std::abs(sum)/count;
        }
        return std::array<double,2>{fit,phase};
    };
    std::vector<std::array<double,4>> scores604;
    for (const auto& w : shared604) {
        auto a = values604(w,corr), b = values604(w,raw604);
        scores604.push_back({a[0],b[0],a[1],b[1]});
    }
    int leader = -1;
    bool valid = !shared604.empty();
    double phaseGap = 1e300;
    for (int col = 0; valid && col < 4; ++col) {
        double best = -1e300, next = -1e300;
        int index = -1;
        for (int i = 0; i < int(shared604.size()); ++i) {
            double x = scores604[i][col];
            if (!std::isfinite(x)) { valid = false; break; }
            if (x > best) { next = best; best = x; index = i; }
            else next = std::max(next,x);
        }
        if (best-next <= 1e-8 || (col && index != leader)) valid = false;
        if (col>=2) phaseGap = std::min(phaseGap,best-next);
        leader = index;
    }
    bool changed = valid && refined != shared604[leader];
    if (changed) refined = shared604[leader];
    std::fprintf(stderr,"Joint %ld %zu %d %d %.12g\n",
        (pos-in.start_sym)/(nsym*kWalshLen)-1,shared604.size(),
        int(valid),int(changed),phaseGap);
}
