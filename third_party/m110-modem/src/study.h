#pragma once
#include <cstdio>
#include <cstdlib>
#include <string_view>

// The worker supplies a technique only. Selection uses detected modes.
namespace study {
inline std::string_view variant() {
    static const char* v = std::getenv("M110_STUDY");
    return v ? v : "";
}
inline bool short_path() {
    auto v = variant();
    return v == "short" || v == "one" || v == "light" || v == "heavy"
        || v == "brief" || v == "damp" || v == "split" || v == "joint";
}
inline bool high(int rate) { return rate == 600 || rate == 1200 || rate == 2400; }
inline bool low(int rate) { return rate == 150 || rate == 300; }
inline bool add(int rate) {
    return (high(rate) && short_path()) || (low(rate) && variant() == "repeat");
}
inline void mark(const char* path, int rate, int frames) {
    std::fprintf(stderr, "study %s %d %d\n", path, rate, frames);
}
}
