#!/usr/bin/env python3
"""Tiny metadata-only fixtures for the I18 join and the wrong-count bounds."""
import copy
from itertools import product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit639 as audit


class Audit(unittest.TestCase):
    def setUp(self):
        s = self.spec = copy.copy(confirmation)
        key = "2400S/long-awgn-lo/000"
        s.tasks = {k:v for k,v in s.tasks.items() if v["input"] in (key,"smoke")}
        s.rows = {key:s.rows[key]}
        s.size = 9
        self.records = []
        for k,t in s.tasks.items():
            h = audit.sha(s.lib.payload(t["payload_seed"],t["bytes"]))
            smoke = k=="smoke"
            signal = dict(clean_sha256="a"*64,audio_sha256=("a" if smoke else "b")*64,frames=48000)
            if not smoke:
                signal["channel"]=dict(snr_db="8",paths="0")
            rows = [dict(profile=p,cell=c,delivered_bytes=t["bytes"],delivered_sha256=h,mode="2400S",
                         exact=True,accepted=True,complete=True,fallbacks=0) for p,c in t["observations"]]
            self.records.append(dict(schema=s.lib.SCHEMA,design=s.lib.DESIGN,task_id=k,seed=t["channel_seed"],
                                     input=t["input"],modem_commit=audit.MODEM,patch_sha256=audit.PATCH,
                                     plan_sha256=s.plan_hash,binaries=s.binaries,payload_sha256=h,signal=signal,
                                     observations=rows,host=dict(machine="aarch64")))

    def test_split_and_receipt(self):
        s = self.spec
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            trusted = dict(request=s.request,accepted={})
            for i,r in enumerate(self.records):
                dest = root/str(i)
                dest.mkdir()
                data = s.lib.encode(r)
                trusted["accepted"][r["task_id"]] = audit.sha(data)
                (dest/"result.json").write_bytes(data)
                (dest/"receipt.sha256").write_text(audit.sha(data)+"\n")
            m = root/"accepted.json"
            m.write_bytes(s.lib.encode(trusted))
            def read():
                return audit.join(s,audit.verified(s,root,m))
            self.assertEqual(len(read()),2)
            trusted["accepted"][r["task_id"]] = "0"*64
            m.write_bytes(s.lib.encode(trusted))
            with self.assertRaisesRegex(ValueError,"manifest mismatch"):
                read()

    def test_fail_closed(self):
        for reason,change in (
            ("duplicate",lambda r:r.append(r[1])),
            ("incomplete",lambda r:r.pop()),
            ("split waveform",lambda r:r[1]["signal"].update(audio_sha256="c"*64)),
            ("split waveform",lambda r:r[1]["signal"].update(clean_sha256="c"*64)),
            ("unplanned cell",lambda r:r[1]["observations"].pop()),
            ("exact label",lambda r:r[1]["observations"][0].update(exact=False)),
            ("binary drift",lambda r:r[1].update(patch_sha256="a"*64)),
            ("binary drift",lambda r:r[1].update(seed=0)),
            ("architecture",lambda r:r[1]["host"].update(machine="x86_64")),
            ("verdict types",lambda r:r[1]["observations"][0].update(accepted=1))):
            r = copy.deepcopy(self.records)
            change(r)
            with self.subTest(reason=reason),self.assertRaisesRegex(ValueError,reason):
                audit.join(self.spec,r)

    def test_distinct_wrong_bytes(self):
        g = audit.join(self.spec,self.records)
        name = next(iter(self.spec.rows))
        mf = g[name,"MF"]
        for c,h in (("short","c"),("short+wide+p6","d")):
            mf[c].update(delivered_sha256=h*64,exact=False)
        mf["short+wide"].update(complete=False)
        mf["short+wide+p6+d50"].update(exact=False,delivered_bytes=360,delivered_sha256="e"*64)
        counts = audit.compare(self.spec,g)
        a = counts["MF/short/short+wide+p6/2400S/long-awgn-lo"]
        b = counts["MF/stock/short+wide+p6/2400S/long-awgn-lo"]
        self.assertEqual((a["shared"],a["shared_bytes"],b["new"],b["exact_to_wrong"]),(1,0,1,1))
        self.assertEqual(counts["MF/stock/short+wide/2400S/long-awgn-lo"]["incomplete_exact"],1)
        d50 = counts["MF/short+wide+p6/short+wide+p6+d50/2400S/long-awgn-lo"]
        self.assertEqual((d50["shared"],d50["wrong_shorter"],d50["shared_bytes"]),(1,1,0))
        self.assertFalse(audit.wrong(dict(accepted=None,complete=True,exact=False)))

    def test_bounds(self):
        for n in range(1,6):
            pairs = {}
            for bits in product(range(4),repeat=n):
                a,b = sum(x&1 for x in bits),sum(x>>1 for x in bits)
                pairs.setdefault((a,b),[]).append((bits.count(3),bits.count(2)))
            for (a,b),z in pairs.items():
                self.assertEqual(audit.bounds(n,a,b),
                                 {k:[min(xs),max(xs)] for k,xs in zip(("shared","new"),zip(*z))})


if __name__=="__main__":
    confirmation = audit.load(Path(sys.argv.pop(1)),"79")
    unittest.main()
