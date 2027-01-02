#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
root=$(CDPATH='' cd "$(dirname "$0")" && pwd)
out=${1:-build}
jobs=${JOBS:-4}
cmake -S "$root" -B "$out/dsp" -DMODEM_AIR=ON -DCMAKE_BUILD_TYPE=Release
cmake --build "$out/dsp" -j "$jobs"
cmake -S "$root/third_party/m110-modem" -B "$out/bM" -DCMAKE_BUILD_TYPE=Release
cmake --build "$out/bM" -j "$jobs" --target m110a_rx m110a_tx modem_tx_wav m110d_tx m110d_rx \
  m110_lan hfchansim test_appa_proto test_appd_preamble test_modem_tx
ctest --test-dir "$out/dsp" --output-on-failure
ctest --test-dir "$out/bM" --output-on-failure -R '^(test_appa_proto|test_appd_preamble|test_modem_tx)$'
sh "$root/tests/recordings/stamp_build.sh" "$out"
