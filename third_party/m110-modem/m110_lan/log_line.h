// SPDX-License-Identifier: GPL-3.0-or-later
// m110_lan's log line: prefix, text and newline in one write.
//
// stderr is unbuffered, so every stdio call on it is a write of its own. A line made of three
// calls let another thread's line land inside it: "m110_lan: observer read 2909040" followed
// by the rest of the first line, where a harness reads lines by their first word.
#ifndef M110_LAN_LOG_LINE_H
#define M110_LAN_LOG_LINE_H

#include <cstdarg>
#include <cstdio>
#include <string>

namespace m110_lan {

/// `prefix`, the formatted text and a newline, as one string
inline std::string format_line(const char* prefix, const char* fmt, va_list ap) {
    std::string line(prefix);
    va_list count;
    va_copy(count, ap);
    const int n = std::vsnprintf(nullptr, 0, fmt, count);
    va_end(count);
    if (n > 0) {
        const size_t at = line.size();
        line.resize(at + static_cast<size_t>(n) + 1);
        std::vsnprintf(&line[at], static_cast<size_t>(n) + 1, fmt, ap);
        line.resize(at + static_cast<size_t>(n));
    }
    line += '\n';
    return line;
}

/// One line to `out` in one stdio call, so lines of several threads never mix
inline void write_line(std::FILE* out, const char* prefix, const char* fmt, va_list ap) {
    const std::string line = format_line(prefix, fmt, ap);
    std::fwrite(line.data(), 1, line.size(), out);
}

}  // namespace m110_lan

#endif  // M110_LAN_LOG_LINE_H
