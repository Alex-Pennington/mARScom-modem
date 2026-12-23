#!/bin/sh
# run.sh ROW SECONDS SEED OFFSET: make the signal, decode with the experiment receiver
cd "$(dirname "$0")/../.."; export TMPDIR=$PWD/build/tmp
d=build/rescue/$(echo $1 | sed 's/110D-C-//;s/VL-poor//')_s$3_o$4
nice python3 build/rescue/make.py $1 $2 $3 $4 $d || exit 1
rm -f $d/x.bin; mkdir -p $d/out
APPC_XLOG=$d/x.bin nice timeout 1200 build/rescue/appc_rx_x --out-dir $d/out $d/rx96.wav > $d/rx.jsonl; echo "$d rc=$?"
python3 -I build/rescue/score.py $d
