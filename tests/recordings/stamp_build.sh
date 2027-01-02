#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Writes BUILD_DIR/BUILD_STAMP: the commit of this checkout, whether its tracked files had changes, and the
# SHA-256 of every modem program in the build. Run it right after the build, in the same job: the programs
# carry no version of their own, so the stamp is the record of which commit they were built from.
# make_recordings.py refuses a build whose stamp is missing, names another commit, or whose programs no longer
# match the hashes. usage: sh tests/recordings/stamp_build.sh [BUILD_DIR]
set -eu
root=$(CDPATH='' cd "$(dirname "$0")/../.." && pwd)
out=$(CDPATH='' cd "${1:-build}" && pwd)
commit=$(git -C "$root" rev-parse HEAD)
dirty=no
if [ -n "$(git -C "$root" status --porcelain --untracked-files=no)" ]; then dirty=yes; fi
{
  echo "commit $commit"
  echo "dirty $dirty"
  cd "$out"
  for f in bM/bin/modem_tx_wav bM/bin/m110a_rx bM/bin/m110a_tx bM/bin/m110d_tx bM/bin/m110d_rx bM/bin/m110_lan \
           bM/bin/hfchansim dsp/appc_tx dsp/appc_rx conformance/m110d_chan; do
    if [ -f "$f" ]; then sha256sum "$f"; fi
  done
} > "$out/BUILD_STAMP.tmp.$$"
mv "$out/BUILD_STAMP.tmp.$$" "$out/BUILD_STAMP"
