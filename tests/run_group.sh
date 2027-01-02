#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# One harness group in one run: build the programs, stamp the build with this checkout's commit, make the
# recordings from that build, name the programs to the tests through the variables they read, then run the
# group's tests. Nothing is taken from an earlier build or an earlier recording. A program that did not build
# stops the run before any test, so no test skips for want of one.
#
#   sh tests/run_group.sh modem        test_archive_check, test_m110a_check, test_live_110a,
#                                      test_conformance_batch, test_conformance_runner
#   sh tests/run_group.sh appa-tx      test_appa_tx
#   sh tests/run_group.sh live-110d    test_live_110d
#
# BUILD_DIR defaults to $CONF_BUILD, else ./build under the checkout. JOBS sets the build parallelism (4).
# The recordings are written to tests/recordings/ and are not committed.
set -eu
group=${1:?usage: run_group.sh modem|appa-tx|live-110d}
root=$(CDPATH='' cd "$(dirname "$0")/.." && pwd)
build=${CONF_BUILD:-$root/build}
jobs=${JOBS:-4}
cd "$root"

case "$group" in
  modem)
    bm="m110a_rx modem_tx_wav m110d_tx m110d_rx m110_lan"
    dsp="appc_tx appc_rx"
    record=yes
    tests="test_archive_check test_m110a_check test_live_110a test_conformance_batch test_conformance_runner" ;;
  appa-tx)
    bm="m110_lan"
    dsp=""
    record=no
    tests="test_appa_tx" ;;
  live-110d)
    bm="m110d_tx m110d_rx"
    dsp=""
    record=yes
    tests="test_live_110d" ;;
  *) echo "run_group.sh: unknown group $group" >&2; exit 2 ;;
esac

cmake -S "$root/third_party/m110-modem" -B "$build/bM" -DCMAKE_BUILD_TYPE=Release
# shellcheck disable=SC2086
cmake --build "$build/bM" -j "$jobs" --target $bm
if [ -n "$dsp" ]; then
  cmake -S "$root" -B "$build/dsp" -DCMAKE_BUILD_TYPE=Release
  # shellcheck disable=SC2086
  cmake --build "$build/dsp" -j "$jobs" --target $dsp
fi
for p in $bm; do test -x "$build/bM/bin/$p" || { echo "run_group.sh: $build/bM/bin/$p did not build" >&2; exit 1; }; done
for p in $dsp; do test -x "$build/dsp/$p" || { echo "run_group.sh: $build/dsp/$p did not build" >&2; exit 1; }; done
ln -sf "$root/third_party/m110-modem/test/rx/reencode_check.py" "$build/bM/bin/reencode_check.py"

sh "$root/tests/recordings/stamp_build.sh" "$build"
if [ "$record" = yes ]; then
  python3 -I "$root/tests/recordings/make_recordings.py" --build "$build"
fi

export CONF_BUILD="$build"
export LIVE_110A_MODEM="$build/bM/bin/m110_lan"
export LIVE_110A_TXWAV="$build/bM/bin/modem_tx_wav"
export GALE_M110D_TX="$build/bM/bin/m110d_tx"
export GALE_M110D_RX="$build/bM/bin/m110d_rx"
if [ -n "$dsp" ]; then
  export GALE_APPC_TX="$build/dsp/appc_tx"
  export GALE_APPC_RX="$build/dsp/appc_rx"
fi

rc=0
for t in $tests; do
  echo "== $t"
  python3 -I "$root/tests/$t.py" -v || rc=1
done
exit $rc
