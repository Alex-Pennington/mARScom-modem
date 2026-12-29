#!/usr/bin/env bash
set -euo pipefail
work=$(realpath "$1")
cd "$work/third_party/m110-modem"
python3 -I - <<'PY'
from pathlib import Path
s=Path('api/trial.cpp').read_text()
site='                auto trial = S.pcv();'
assert s.count(site)==1
Path('api/power836.cpp').write_text(s.replace(site,site+r"""
                if (S.data_base || S.p!=40 || S.bf!=36) std::abort();
                const auto from836=std::max(0,S.dfe->frames());
                const auto end836=std::min(size_t(288),trial.size()/40);
                if (size_t(from836)<end836 && end836>216) {
                    FILE *out=std::fopen("power836.txt","a");
                    if (!out) std::abort();
                    for (size_t f=std::max(216,from836); f<end836; ++f) {
                        double sum=0;
                        for (size_t j=0;j<40;++j) sum+=std::norm(trial.at(40*f+j));
                        std::fprintf(out,"%zu %.17g\n",f,sum/40);
                    }
                    std::fclose(out);
                }
"""))
PY
g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -ffile-prefix-map="$work"=. \
    -D_USE_MATH_DEFINES api/power836.cpp test/rx/observe.cpp -o "$work/power836"
