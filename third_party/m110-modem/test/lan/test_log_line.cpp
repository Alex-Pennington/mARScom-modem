// SPDX-License-Identifier: GPL-3.0-or-later
// m110_lan's log line is one write (m110_lan/log_line.h).
//
// stderr is unbuffered: every stdio call on it is a write of its own. A log line written as
// prefix, text and newline in three calls let a line of another thread land inside it, e.g.
//   m110_lan: observer read 2909040
//   rx: burst 1 block 91: ...
// and a harness that reads lines by their first word lost `observer read`.
//
// 1. Through an unbuffered stream that records each write: one line is one write, whatever
//    its length, and the three-call form is three.
// 2. Four threads write 2000 lines each to one unbuffered stream over a file opened for
//    append, as a redirected stderr is: every line read back is one of the lines written, whole.
//
// Run: test_log_line            (exit 0 when every check passes)
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include "m110_lan/log_line.h"
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <fstream>
#include <string>
#include <thread>
#include <unistd.h>
#include <vector>

static void line(std::FILE* f, const char* prefix, const char* fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    m110_lan::write_line(f, prefix, fmt, ap);
    va_end(ap);
}

static int check(bool ok, const char* what) {
    std::printf("%s ... %s\n", what, ok ? "ok" : "FAIL");
    return ok ? 0 : 1;
}

#ifdef __GLIBC__
static ssize_t record(void* cookie, const char* buf, size_t n) {
    static_cast<std::vector<std::string>*>(cookie)->emplace_back(buf, n);
    return static_cast<ssize_t>(n);
}
#endif

int main() {
    int failed = 0;
#ifdef __GLIBC__
    {
        std::vector<std::string> writes;
        cookie_io_functions_t io = {nullptr, record, nullptr, nullptr};
        std::FILE* f = fopencookie(&writes, "w", io);
        setvbuf(f, nullptr, _IONBF, 0);
        line(f, "m110_lan: ", "rx: burst %d block %d", 1, 91);
        failed += check(writes.size() == 1 && writes[0] == "m110_lan: rx: burst 1 block 91\n", "a line is one write");
        writes.clear();
        const std::string big(20000, 'x');
        line(f, "m110_lan: ", "%s", big.c_str());
        failed += check(writes.size() == 1 && writes[0] == "m110_lan: " + big + "\n", "a 20000 character line is one write");
        writes.clear();
        line(f, "", "observer read %d", 2909040);
        failed += check(writes.size() == 1 && writes[0] == "observer read 2909040\n", "no prefix: one write");
        writes.clear();
        std::fprintf(f, "m110_lan: ");  // the form this replaces
        std::fprintf(f, "rx: burst %d block %d", 1, 91);
        std::fprintf(f, "\n");
        failed += check(writes.size() == 3, "the three-call form is three writes");
        std::fclose(f);
    }
#endif
    {
        char path[] = "/tmp/test_log_line_XXXXXX";
        const int fd = mkstemp(path);
        if (fd < 0) return check(false, "temporary file");
        fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_APPEND);
        std::FILE* f = fdopen(fd, "a");
        setvbuf(f, nullptr, _IONBF, 0);
        const int threads = 4, lines = 2000;
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; t++)
            pool.emplace_back([f, t] {
                for (int i = 0; i < lines; i++) {
                    if (t == 0) line(f, "", "observer read %d", 1000000 + i);
                    else line(f, "m110_lan: ", "rx: burst %d block %d: block quality 40.0 dB", t, i);
                }
            });
        for (auto& t : pool) t.join();
        std::fclose(f);
        std::ifstream in(path);
        std::string s;
        long whole = 0, mixed = 0;
        while (std::getline(in, s)) {
            int a = 0, b = 0, used = 0;
            const bool observer = std::sscanf(s.c_str(), "observer read %d%n", &a, &used) == 1 && used == static_cast<int>(s.size());
            used = 0;
            const bool log = std::sscanf(s.c_str(), "m110_lan: rx: burst %d block %d: block quality 40.0 dB%n", &a, &b, &used) == 2 &&
                             used == static_cast<int>(s.size());
            (observer || log ? whole : mixed)++;
        }
        unlink(path);
        failed += check(whole == static_cast<long>(threads) * lines && mixed == 0, "four threads: every line whole");
    }
    std::printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}
