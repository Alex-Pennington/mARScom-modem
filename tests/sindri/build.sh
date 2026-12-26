#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath "$1")
variant=$2
d="$out/$variant"
mkdir -p "$d/third_party"
case "$variant" in
  84)
    inc=third_party/m110-modem/src
    mkdir -p "$d/$inc/modem"
    cp "$inc/modem/viterbi.h" "$d/$inc/modem/"
    (cd "$d" && patch -s -F0 -p1) < tests/sindri/84/ring.patch
    for prog in property bench; do
      for arm in base ring; do
        flags=()
        if [[ $arm == ring ]]; then flags=(-DM110A_RESEARCH_SURVIVOR_RING -I"$d/$inc"); fi
        "${CXX:-g++}" -std=c++17 -O2 "${flags[@]}" -I"$inc" "tests/sindri/84/$prog.cpp" -o "$d/$prog-$arm"
      done
    done ;;
  historical|current)
    cp -R third_party/m110b-appc "$d/third_party/"
    (cd "$d" && patch -s -F0 -p1) < "tests/sindri/85/$variant.patch"
    src="$d/third_party/m110b-appc/src"
    flags=()
    if [[ $variant == current ]]; then flags=(-DCURRENT_RX); fi
    cc=("${CXX:-g++}" -std=c++17 -O3 "${flags[@]}" -pthread -I"$src" -I"$PWD/tests/sindri/85" -I"$PWD/third_party/m110-modem/src")
    (cd "$d" && "${cc[@]}" -c "$src"/*.cpp)
    "${cc[@]}" "$d"/*.o tests/sindri/85/paired.cpp -o "$d/paired"
    if [[ $variant == current && ${3:-} == replay ]]; then
      "${cc[@]}" "$d"/*.o third_party/m110b-appc/tests/test_appc.cpp -o "$d/regression"
      "$d/regression" --post-eom
      "$d/regression" --stream
    fi ;;
  *) exit 2 ;;
esac
if [[ $variant == 84 && ${3:-} == replay ]]; then
  modem=third_party/m110-modem
  cc=("${CXX:-g++}" -std=c++17 -O2 -pthread -I"$modem" -I"$modem/src")
  for arm in base ring; do
    mkdir -p "$d/$arm"
    flags=()
    if [[ $arm == ring ]]; then flags=(-DM110A_RESEARCH_SURVIVOR_RING -I"$d/$inc"); fi
    "${cc[0]}" "${flags[@]}" "${cc[@]:1}" "$modem/api/modem_rx.cpp" "$modem/test/rx/stream_vs_whole.cpp" -o "$d/$arm/stream_vs_whole"
  done
  "${cc[@]}" "$modem/api/modem_tx.cpp" "$modem/test/tx/modem_tx_wav.cpp" -o "$d/base/modem_tx_wav"
  "${cc[@]}" "$modem/hfchansim/main.cpp" -o "$d/base/hfchansim"
fi
