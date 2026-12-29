#!/usr/bin/env bash
# Collect the same individual observations in the adjacent block too.
set -euo pipefail
sed -e "/^anchor,trace = EXTRA/a assert trace.count('S.blocks_fed==7')==1\ntrace = trace.replace('S.blocks_fed==7','S.blocks_fed==7 || S.blocks_fed==8')" \
    -e 's/terms852/terms860/g' -e 's/}852/}860/' tests/sindri/90/terms852.sh | bash -s -- "$1"
