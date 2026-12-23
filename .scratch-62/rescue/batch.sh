#!/bin/sh
# batch.sh "ROWNUM SEED OFFSET" ...
cd "$(dirname "$0")/../.."
for r in "$@"; do set -- $r; build/rescue/run.sh 110D-C-$1VL-poor 300 $2 $3; done
echo BATCHDONE
