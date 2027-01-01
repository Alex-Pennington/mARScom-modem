// SPDX-License-Identifier: GPL-3.0-or-later
// Offline extension to CW23. Only remove a delivery, never change its contents.
static bool cw26_conflict(const RxResult& stock, int word,
                          const AppDRx::Cw06Trial (&test)[2],
                          const std::vector<Cw06Word>& stages) {
    // cw23_word already checked the header, delivered word and local hit run.
    if (word < 2 || !stock.eom || stock.eom_bit != 8*long(stock.bytes.size()) ||
        size_t(word) >= stock.bytes.size()/5 || size_t(word) >= stages.size()) return false;
    const auto& native = stages[word];
    if (native.arm || native.second < 0 || native.second == native.last) return false;
    const bool three = native.first != native.second && native.first != native.last;
    const auto offset = 5u*size_t(word);
    for (int arm = 1; arm <= 2; ++arm) {
        const auto& view = test[arm-1].decoded;
        if (!view.payload_attempted || !view.eom || view.eom_bit != stock.eom_bit ||
            view.wid.raw != stock.wid.raw || view.bytes.size() != stock.bytes.size()) return false;
        long long value = 0;
        for (size_t k = 0; k < stock.bytes.size(); ++k) {
            if (k >= offset && k < offset+5)
                value = (value << 8) | static_cast<unsigned char>(view.bytes[k]);
            else if (stock.bytes[k] != view.bytes[k]) return false;
        }
        if (value == native.last || (!three && value != native.second) ||
            view.bytes != test[0].decoded.bytes) return false;
        int j = 0;
        for (const auto& w : stages) {
            if (w.arm != arm) continue;
            if (j++ == word && (w.first != value || w.second != value || w.last != value))
                return false;
        }
        if (j <= word) return false;
    }
    return true;
}
