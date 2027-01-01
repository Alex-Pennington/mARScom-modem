// SPDX-License-Identifier: GPL-3.0-or-later
// Offline single-message diagnostic. A missing decision is -1.
struct Cw06Word {
    int arm;
    double quality;
    bool alt, weak;
    long long first = -1, second = -1, last = -1;
};
inline int cw06_arm = 0;
inline std::vector<Cw06Word> cw06_words;
inline long long cw06_pack(const std::vector<int>& v) {
    if (v.size() != 40) std::abort();
    long long word = 0;
    for (int i = 0; i < 40; ++i) word = (word << 1) | v[(i+34)%40];
    return word;
}
