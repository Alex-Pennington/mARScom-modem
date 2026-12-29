#!/usr/bin/env bash
set -euo pipefail
# Same isolated, known window as 834. Only one intermediate step.
p=$(dirname "$0")
sed -e 's/252 ? \.25f/252 ? .5f/' -e 's@/step834"@/half835"@' "$p/step834.sh" | bash -s -- "$1"
