// SPDX-License-Identifier: GPL-3.0-or-later
// Standalone main for the exact 604im metric. No reference word as input.
int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n;
    while (std::cin >> n) {
        if (n < 6 || n > 40) return 2;
        Audit a(n);
        Score best = unreachable;
        Word winner = 0, ties = 0;
        struct Node { Score value; Word path, count; };
        for (int s = 0; s < states; ++s) {
            Node v[2][states];
            std::fill_n(v[0], states, Node{unreachable, 0, 0});
            v[0][s] = {0, 0, 1};
            for (int i = 0; i < n; ++i) {
                const Node* prev = v[i%2];
                for (int q = 0; q < states; ++q) {
                    auto lo = prev[q/2], hi = prev[q/2+32];
                    lo.value += a.branch[i][q];
                    hi.value += a.branch[i][q+64];
                    auto chosen = lo.value >= hi.value ? lo : hi;
                    if (lo.value == hi.value) chosen.count += hi.count;
                    chosen.path = chosen.path*2+(q&1);
                    v[(i+1)%2][q] = chosen;
                }
            }
            auto last = v[n%2][s];
            if (last.value > best) {
                best = last.value;
                winner = (Word(s) << (n-6)) | (last.path >> 6);
                ties = last.count;
            } else if (last.value == best) {
                ties += last.count;
            }
        }
        if (a.metric(winner) != best || !ties) return 3;
        std::cout << winner << ' ' << ties << '\n';
    }
    return std::cin.eof() ? 0 : 2;
}
