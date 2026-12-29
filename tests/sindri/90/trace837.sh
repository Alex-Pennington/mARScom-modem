#!/usr/bin/env bash
# Read available input frames before advance, including frames spanning calls.
set -euo pipefail
work=$(realpath "$1")
cd "$work/third_party/m110-modem"
python3 -I - <<'PY'
from pathlib import Path
s = Path('api/trial.cpp').read_text()
anchor = '                auto trial = S.pcv();'
assert s.count(anchor)==1
Path('api/trace837.cpp').write_text(s.replace(anchor,anchor+r"""
                if (S.data_base || S.p!=40 || S.bf!=36) std::abort();
                const size_t first=S.dfe->frames(), end=trial.size()/40;
                if (first<end) {
                    FILE *out=std::fopen("trace837.txt","a");
                    if (!out) std::abort();
                    for (size_t f=first; f<end; ++f) {
                        double sum=0;
                        for (size_t j=0;j<40;++j) sum+=std::norm(trial.at(40*f+j));
                        std::fprintf(out,"%zu %zu %zu %.17g\n",first,end,f,sum/40);
                    }
                    std::fclose(out);
                }
"""))
PY
g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -ffile-prefix-map="$work"=. \
    -D_USE_MATH_DEFINES api/trace837.cpp test/rx/observe.cpp -o "$work/trace837"
