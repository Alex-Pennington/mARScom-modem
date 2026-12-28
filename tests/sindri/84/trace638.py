#!/usr/bin/env python3
"""I17: construct read-only trace copies of the three study source pins."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

STUDY = "2297da12d052a861427c5309ec6fdec8434dc7dd"
FILES = {
    "compile.py": "1d4400b9b8c4e092a04ba0d576799df8570ea5a37a45f4514a0d748cdb76868f",
    "techniques.csv": "1e838988a05547d1b24c8031eceb7d194780f74ff6518a52ed0da75c4d801dff",
    "pins.json": "592a8ee3532cb86e69a65aa098ffed46e1c4ee63049d3660160c7e3e52df7f68",
    "plan.py": "00890102511852ff9f3a10e41a1100f2df078129c18f7b5ea1e0dcbab8162685",
    "receivers.py": "33e1f7bbf37a245cce7a71b0284aaecd19968b295d456b064ee64c191c9aea10",
    "render.py": "a4522f72a72b67473f6f561359fe9aa2a95a6d515f05117c5730f3c5ef4f73fd",
    "kaiser.txt": "2ce79a3d28bf4c39cc9f742464435ae60b6f0ab6a152d6c7fc92493ae8b7d664",
    "score.py": "c916104e9756cf002e4ccab91497dab0734850e91806bf84f70483a9434d6436"
}
SOURCES = {"mARScom-modem": "5c4f4722a19e0683be2f62ba05fc14476335211d",
           "observed": "cd6a88d9beb198eaedd1e46adff424537677ac2b",
           "candidate": "4293d72c332445a03887b10cc13cab26ef305287"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root, prep):
    for name, h in FILES.items():
        assert sha(prep/"study"/name) == h, name
    pins = json.loads((prep/"study/pins.json").read_text())
    for name in ("matrix.py", "base-cases.csv", "rules.json"):
        assert sha(prep/name) == pins["paul"]["member_sha256"]["reproduce/"+name]
    for name, rev in SOURCES.items():
        src = root/"sources"/name
        def git(*a):
            return subprocess.check_output(["git", "-C", str(src), *a], text=True).strip()
        assert git("rev-parse", "HEAD") == rev and not git("status", "--porcelain", "--untracked-files=no")
        if name == "candidate":
            assert (root/"sources/geometry.cpp").resolve() == Path(git("rev-parse", "--show-toplevel"))/"experiments/m110a-study/geometry.cpp"


HEADER = r'''#pragma once
#include <cstdio>
#include <cstdlib>
#include <string>
namespace tap638 {
inline FILE* open(const char *name) {
    auto root = std::getenv("TRACE638");
    if (!root) std::abort();
    FILE* f = std::fopen((std::string(root)+"/"+name).c_str(),"ab");
    if (!f) std::abort();
    return f;
}
template<class V> inline void save(const char* name, const V& v, size_t start=0) {
    if (start>=v.size()) return;
    auto f=open(name);
    if (std::fwrite(v.data()+start, sizeof(v[0]), v.size()-start, f)!=v.size()-start) std::abort();
    if (std::fclose(f)) std::abort();
}
template<class... T> inline void event(const char* fmt, T... args) {
    auto f=open("events");
    std::fprintf(f,fmt,args...);
    std::fputc(10,f);
    if (std::fclose(f)) std::abort();
}
}
'''


def instrument(directory, candidate):
    def inject(path, changes):
        f = directory/path
        s = f.read_text()
        for anchor, lines in changes:
            assert s.count(anchor) == 1, (f, anchor, s.count(anchor))
            s = s.replace(anchor, anchor+'\n'+lines)
        f.write_text('#include "tap638.h"\n'+s)

    (directory/"src/tap638.h").write_text(HEADER)
    inject("src/modem/m110a_codec.h", [
        ("viterbi.decode_block(soft_for_viterbi, decoded_bits, true);",
         '''            tap638::event("FEC %zu %zu",soft_for_viterbi.size(),decoded_bits.size());
            tap638::save("fec",soft_for_viterbi);
            tap638::save("bits",decoded_bits);''')])
    inject("api/modem_rx.cpp", [
        ("std::vector<complex_t> phase_corrected = brain_result.data_symbols;",
         '''        tap638::event("FILE %d %ld %d %.9g %d",brain_result.start_sample,
            decoder.data_start(brain_result),brain_result.countdown,brain_result.freq_offset_hz,block_frames_);
        tap638::save("symbols",brain_result.data_symbols);
        for(auto f:brain_result.grid_step_frames) tap638::event("STEP %ld",long(f));'''),
        ("S.data_total += S.data.size() - n0;", '        tap638::save("symbols",S.data,n0);'),
        ("const std::string other = S.cfg.mode == Mode::AUTO ? \"\" : preamble_contradicts(S.br, S.mode_id);",
         '''        tap638::event("LIVE %d %ld %d %.9g %d %zu",S.br.start_sample,S.grid->data_start(),
            S.br.countdown,S.br.freq_offset_hz,S.bf,size_t(S.cut));
        for(const auto& step:S.grid->steps()) tap638::event("STEP %ld %ld",step.frame,step.shift);
        tap638::event("FEC %zu %zu",S.fec_input.size(),S.bits.size());
        tap638::save("fec",S.fec_input);
        tap638::save("bits",S.bits);'''),
        ("result.data = std::move(decoded);",
         '''        tap638::event("END %d %d %ld %d %d %d %zu %.9g %.9g %.9g %.9g %d %d %d",
             mode_cfg.bps,block_frames,eom_bit,int(result.eom_sequence),int(result.eom_detected),
             int(result.success),result.data.size(),result.quality_db,result.quality_threshold_db,
             result.block_quality_min_db,result.block_quality_threshold_db,int(mmse),int(result.acq_multipath),result.countdown);
        tap638::save("judged",result.data);
        for(size_t j=0;j<result.block_quality_db.size();j++)
            tap638::event("QUALITY %zu %.9g %ld",j,result.block_quality_db[j],
                          j<result.block_fec_mismatches.size()?long(result.block_fec_mismatches[j]):-1L);''')])
    if candidate:
        inject("src/equalizer/mmse_turbo.h", [
            ("std::vector<float> ext, app;",
             '''            tap638::event("PASS %d 0 %zu %d %d %.12g",it,dil.size(),int(pre_),int(post_),sigma2_);
            tap638::save("llr",dil);'''),
            ("dil = il_.deinterleave_float(blk);",
             '''            tap638::event("PASS %d %zu %zu %d %d %.12g",it,size_t(sblock_),dil.size(),int(pre_),int(post_),sigma2_);
            tap638::save("llr",dil);''')])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("prep",type=Path)
    args = p.parse_args()
    base, prep = args.root.resolve(), args.prep.resolve()
    check(base,prep)
    target = base/"trace/sources"
    target.mkdir(parents=True)
    for name in SOURCES:
        sub = Path("third_party/m110-modem") if name=="mARScom-modem" else Path()
        dest = target/name/sub
        shutil.copytree(base/"sources"/name/sub, dest)
        instrument(dest,name=="candidate")
    shutil.copyfile(base/"sources/geometry.cpp",target/"geometry.cpp")
    print("Trace copies ready",flush=True)
    subprocess.run(["python3","-I",str(prep/"study/compile.py"),"x86_64","--parts","stock","experiment",
                    "--jobs","2"],cwd=target.parent,check=True)


if __name__=="__main__":
    main()
