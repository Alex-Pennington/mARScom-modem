#!/usr/bin/env bash
# Build a diagnostic from the temporary #100 trial. No edits to the pinned build.
set -euo pipefail
work=$(realpath "$1")
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp -R "$work/third_party/m110-modem" "$stage/src"
cd "$stage/src"
python3 -I - <<'PY'
from pathlib import Path
p = Path('src/equalizer/frame_dfe.h')
s = p.read_text()
member = '    int frames() const { return frame_; }'
assert s.count(member)==1
s = s.replace(member,member+'\n    bool trace834=false;')
api = Path('api/trial.cpp')
src = api.read_text()
call = '                S.dfe->advance(trial,S.eof,S.eq);'
assert src.count(call)==1
api.write_text(src.replace(call,'                S.dfe->trace834=true;\n'+call))
anchor = '            // Get current frame data and probes'
assert s.count(anchor)==1
p.write_text(s.replace(anchor,r"""
            if (trace834 && (frame_==252 || frame_==288)) {
                if (data_step_!=4 || block_frames_!=36) std::abort();
                const auto base=config(false,true);
                dfe_.set_step(base.mu_ff*(frame_==252 ? .25f : 1.f),base.mu_fb);
            }
"""+anchor))
PY
g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -ffile-prefix-map="$stage"=. \
    -D_USE_MATH_DEFINES api/trial.cpp test/rx/observe.cpp -o "$work/step834"
