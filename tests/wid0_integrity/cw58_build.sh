#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Local build only, from the #113 build sequence at 9bde8b2.
# No network, packaging or task execution.
set -euo pipefail
umask 077
p=$(cd "$(dirname "$0")" && pwd -P)
root=$(git -C "$p" rev-parse --show-toplevel)
test "$(git -C "$root" rev-parse HEAD:third_party/m110-modem/src/m110d)" = 6bac8a90f66ceb6035023f95cac16c25505a1010
w=$(cd "${1:?existing external work directory}" && pwd -P)
case "$w/" in "$root/"*) exit 2;; esac
cd "$w"
python3 -B "$p/cw08.py" "$w/b08" build
python3 -B "$p/cw18.py" "$w/b18" "$w/b08" build
python3 -B "$p/cw19.py" "$w/b19" "$w/b18" "$w/b08" build
for i in 21 23; do
  python3 -B "$p/cw$i.py" "$w/b$i" "$w/b19" "$w/b18" "$w/b08" build
done
python3 -B "$p/cw28.py" "$w/b28" "$w/b21" "$w/b18" "$w/b08" build
python3 -B "$p/cw29.py" "$w/b29" "$w/b23" "$w/b18" "$w/b08" build
python3 -B "$p/cw30.py" "$w/b30" "$w/b28" "$w/b18" "$w/b08" build
python3 -B "$p/cw32.py" "$w/b32" "$w/b29" "$w/b30" "$w/b18" "$w/b08" build
python3 -B "$p/cw38.py" build "$w/b38" "$w/b32" "$w/b29" "$w/b18" "$w/b08"
python3 -B "$p/cw33.py" "$w/b33" "$w/b28" "$w/b30" "$w/b18" "$w/b08" build
python3 -B "$p/cw37.py" build "$w/b37" "$w/b33" "$w/b28" "$w/b18" "$w/b08"
python3 -B "$p/cw40.py" build "$w/b40" "$w/b38" "$w/b37" "$w/b29" "$w/b28" "$w/b18" "$w/b08"

echo 'c0518f00144236bc40e60e6c83e5d3612e755624ef123f3b2bfd3bea86438d89  b40/main.cpp
05cd1bbba21b56ccc4e3e83cd87b3d586660c3b854e33f483418e22a825fd711  b40/m110d/appd_rx.h' | sha256sum -c -
python3 -B "$p/cw46.py" build "$w/b46" "$w/b40" "$w/b18" "$w/b08"
python3 -B "$p/cw49.py" build "$w/b49" "$w/b46" "$w/b18" "$w/b08"
(cd "$w/b49" && echo 'ca02b6bce619b98ac92fa1031a3108801d2b7319fa2f6a9000d83ca99b66540c  main.cpp
c77a6d0ed7965767276bfc0464fc6b30f3a275cb23c07c33284f09181f090da6  m110d/appd_rx.h
7b8e8fb93d380e3e8974cc33927ac902a123f31e13328794e241f18c24412e95  m110d/appd_walsh.h' | sha256sum -c -)
