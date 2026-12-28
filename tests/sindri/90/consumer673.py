"""I16. Reconstruct Appendix A transfers offline from 662 exact-prefix witnesses."""
import json
from pathlib import Path
import random
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

import check662
from survey654 import require

PIN = '8441166b4dd64f29d19ceba52734959649945981'
ROOT = Path(__file__).resolve().parents[3]
CPP = r"""
#include "appa_proto.h"
#include <iostream>
#include <iterator>
int main() {
    using namespace appa::tcp;
    std::vector<uint8_t> data(std::istreambuf_iterator<char>(std::cin), {});
    if (data.size()!=360 && data.size()!=720) return 1;
    for (size_t i=0; i<data.size(); i+=90) {
        PacketId id{};
        id[11] = 1+i/90;
        auto frame = data_transfer(!i ? FIRST_ONLY :
            (i+90==data.size() ? LAST : CONTINUATION), id, data.data()+i, 90);
        std::cout.write(reinterpret_cast<const char*>(frame.data()), frame.size());
    }
    return !std::cout;
}
"""


def prepare(tmp):
    for path in ('third_party/m110-modem/m110_lan/appa_proto.h', 'tools/live_110a.py'):
        (tmp/Path(path).name).write_bytes(subprocess.check_output(
            ['git', 'show', PIN+':'+path], cwd=ROOT))
    subprocess.run(['g++','-std=c++17','-x','c++','-','-o','fixture'],
                   cwd=tmp, input=CPP.encode(), check=True)
    return runpy.run_path(str(tmp/'live_110a.py'))['AppaParser']


def parse(parser, raw, data):
    p = parser()
    parts = []
    for start in range(0,len(raw),17):
        p.feed(raw[start:start+17])
        while (event := p.take()) is not None:
            kind, payload = event
            i = len(parts)+1
            order = 1 if i==1 else 4 if i*90==len(data) else 3
            require(kind==0 and len(payload)==104 and
                    payload[:14]==bytes([0,order])+i.to_bytes(12,'big'), 'metadata')
            parts.append(payload[14:])
    require(not p.buf and not p.drops and b''.join(parts)==data, 'payload')


def run(path):
    lines = Path(path).read_text().splitlines()
    check662.check(lines,True)
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        parser = prepare(tmp)

        def frame(data):
            raw = subprocess.check_output([tmp/'fixture'],input=data)
            parse(parser,raw,data)
            return raw

        for line in lines:
            row = json.loads(line)
            short = random.Random(row['seed']).randbytes(360)
            long = short + random.Random(row['seed']+100).randbytes(360)
            valid = frame(short)
            require(len(valid)==456 and len(frame(long))==912,'packet extent')
            for stop in ('168000','167200'):
                for label,truth in [('short',short),('long',long)]:
                    # 662 checked bytes equal the short truth and zero overlap errors.
                    count = row[stop][label][1][0]
                    require(frame(truth[:count])==valid,'distinct transfer')
                    require((count==len(truth))==(label=='short'),'length oracle')
            # Hold the changed byte constant. Vary which side of packetization it changes.
            changed = bytes([short[0]^1])+short[1:]
            before = frame(changed)
            after = bytearray(valid)
            after[8+14] ^= 1
            require(before[:112]==after[:112] and before[112:114]!=after[112:114]
                    and before[114:]==after[114:],'CRC contrast')
            p = parser()
            p.feed(after[:114])
            require(p.take() is None and p.drops==1,'damaged packet accepted')
            print(row['seed'],'two cut pairs identical to valid short,',
                  'pre-packet error passes, post-packet error dropped')


if __name__=='__main__':
    run(sys.argv[1])
