#!/usr/bin/env bash
# Use only the temporary directory created by build831.sh.
set -eu
work=$(realpath "$1")
cd "$work/third_party/m110-modem"
python3 -I - <<'PY'
from pathlib import Path
for name in ('modem_rx','trial'):
    path = Path('api')/(name+'.cpp')
    code = path.read_text()
    anchor = '        r.below_quality = !r.passes;'
    assert code.count(anchor)==1
    path.with_name(name+'833.cpp').write_text(code.replace(anchor,r"""
        if (b==7) {
            if (!from_dfe || fb0!=252 || fb1!=288 || S.mcfg.symbol_repetition!=4)
                std::abort();
            const auto sn=frame_snr(E,S.mcfg,fb1,from_dfe,S.bf,S.eq.probe_frames,fb0);
            FILE *out=std::fopen("probe833.txt","a");
            if (!out) std::abort();
            for (size_t j=fb0;j<fb1;++j) std::fprintf(out," %.17g",sn.at(j));
            std::fprintf(out,"\n");
            std::fclose(out);
        }
"""+anchor))
PY
for name in modem_rx trial; do
    g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -ffile-prefix-map="$work"=. \
        -D_USE_MATH_DEFINES "api/${name}833.cpp" test/rx/observe.cpp -o "$work/${name}833"
done
