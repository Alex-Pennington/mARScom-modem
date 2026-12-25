// turbo_hold.h - m110_lan: the bursts a receiver that fell behind its input reads with the DFE
//
// --rx-mmse-budget holds the turbo equaliser's measured cost against a budget, and the measurement
// is of an idle core: it does not see what else the host is doing. A burst the turbo equaliser read
// while the decoder fell behind a paced input shows that the host could not keep up, so the next
// short-interleaver bursts are read with the DFE: one after the first late burst, then the turbo
// equaliser is tried again, and each further late burst doubles the count, to 64. A host that
// cannot keep up so settles at one late burst in 65; one that was only busy for a while is back
// with the turbo equaliser after the hold, and each burst it then keeps up with halves the count.
// docs/m110a-mmse-stream.md, Budget.
#pragma once

#include <algorithm>

namespace m110_lan {

struct TurboHold {
    static constexpr int kMost = 64;
    int count = 0;   // bursts held after the next late one, halved
    int left = 0;    // bursts still to read with the DFE

    /// The next short-interleaver burst is read with the DFE
    bool held() const { return left > 0; }

    /// A burst of a mode the budget concerns has ended on a paced input. turbo: the turbo
    /// equaliser read it. late: the decoder fell behind the input while it did.
    void ended(bool turbo, bool late) {
        if (!turbo) {
            if (left > 0) left--;
        } else if (late) {
            count = std::min(kMost, std::max(1, 2 * count));
            left = count;
        } else {
            count /= 2;
        }
    }
};

}  // namespace m110_lan
