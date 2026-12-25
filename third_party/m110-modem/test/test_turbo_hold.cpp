/**
 * @file test_turbo_hold.cpp
 * @brief m110_lan's TurboHold: the bursts a receiver that fell behind its input reads with the DFE.
 *
 * m110_lan/turbo_hold.h. Checks:
 *   1. a host that keeps up never holds a burst;
 *   2. a host that cannot keep up with the turbo equaliser (every burst it reads is late): the
 *      holds between late bursts are 1, 2, 4, ... 64 bursts and stay at 64, so of the bursts
 *      after the first 127, one in 65 is late and no two late bursts are adjacent;
 *   3. a host that was busy for three bursts and then keeps up: one hold of 1, one of 2, one of 4,
 *      then the turbo equaliser for every burst, and a late burst after eight that kept up is
 *      held for 1 again, not for 8;
 *   4. a burst the DFE read never lengthens a hold, whatever is said of its lateness.
 *
 * Run: test_turbo_hold            (exit 0 when every case passes)
 */

#include "m110_lan/turbo_hold.h"
#include <cstdio>
#include <vector>

using m110_lan::TurboHold;

static int check(bool ok, const char* what) {
    printf("%s ... %s\n", what, ok ? "ok" : "FAIL");
    return ok ? 0 : 1;
}

/// n bursts on a host where a turbo burst is late exactly when slow(i): 1 per burst the turbo
/// equaliser read late, 0 on time, -1 read with the DFE
template <class Slow>
static std::vector<int> run(TurboHold& h, int n, Slow slow) {
    std::vector<int> out;
    for (int i = 0; i < n; i++) {
        const bool turbo = !h.held();
        const bool late = turbo && slow(i);
        h.ended(turbo, late);
        out.push_back(turbo ? (late ? 1 : 0) : -1);
    }
    return out;
}

int main() {
    int failed = 0;
    {
        TurboHold h;
        bool any = false;
        for (int v : run(h, 200, [](int) { return false; })) any = any || v != 0;
        failed += check(!any && !h.held(), "a host that keeps up: every burst with the turbo equaliser");
    }
    {
        TurboHold h;
        const auto v = run(h, 127 + 10 * 65, [](int) { return true; });
        std::vector<int> holds;
        int cur = -1, on_time = 0;
        bool adjacent = false;
        for (size_t i = 0; i < v.size(); i++) {
            if (v[i] == 0) on_time++;
            if (v[i] == 1) {
                if (i > 0 && v[i - 1] == 1) adjacent = true;
                if (cur >= 0) holds.push_back(cur);
                cur = 0;
            } else if (cur >= 0) cur++;
        }
        bool doubling = holds.size() >= 16;
        for (size_t i = 0; i < holds.size(); i++) doubling = doubling && holds[i] == (i < 6 ? 1 << i : 64);
        int late_after = 0;
        for (size_t i = 127; i < v.size(); i++) late_after += v[i] == 1;
        failed += check(doubling && !adjacent && on_time == 0, "a host that cannot keep up: holds of 1, 2, 4 ... 64, then 64");
        failed += check(late_after == 10, "a host that cannot keep up: one late burst in 65");
    }
    {
        TurboHold h;
        int lates = 0;
        const auto v = run(h, 40, [&lates](int) { return lates < 3 ? (++lates, true) : false; });
        const std::vector<int> want = {1, -1, 1, -1, -1, 1, -1, -1, -1, -1};
        bool ok = std::vector<int>(v.begin(), v.begin() + 10) == want;
        for (size_t i = 10; i < v.size(); i++) ok = ok && v[i] == 0;
        failed += check(ok && !h.held(), "busy for three bursts: held 1, 2 and 4, then the turbo equaliser again");
        h.ended(true, true);
        failed += check(h.left == 1, "a late burst after many on time: held for one");
    }
    {
        TurboHold h;
        h.ended(true, true);
        h.ended(true, true);
        const int left = h.left;
        h.ended(false, true);
        failed += check(left == 2 && h.left == 1 && h.count == 2, "a burst the DFE read shortens the hold and no more");
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}
