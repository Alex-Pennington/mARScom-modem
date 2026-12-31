// SPDX-License-Identifier: GPL-3.0-or-later
#include "m110d/appd_rx.h"
#include <fstream>

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    using namespace m110d;
    AppDRx rx[] = {AppDRx(RxOptions{}), AppDRx(RxOptions{})};
    RxResult header[2];
    for (int i = 0; i < 2; ++i) {
        std::ifstream input(argv[i+1], std::ios::binary | std::ios::ate);
        const std::streamoff len = input.tellg();
        if (len <= 0 || len > 8000000 || len % sizeof(double)) return 3;
        input.seekg(0);
        std::vector<double> wave(len/sizeof(double));
        if (!input.read(reinterpret_cast<char*>(wave.data()), len)) return 4;
        header[i] = rx[i].cw04_acquire(wave);
    }
    for (int i : {0, 1})
        for (int j : {i, 1-i})
            rx[i].cw04_decode(header[i], rx[j], i, j);
}
