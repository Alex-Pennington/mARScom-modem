# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only attribution of a split marker. Never fill, move or edit the marker."""
from mix535 import ROOT, Path, np, unpack, json, marker

s = 5300401
p = ROOT/str(s)
path = Path('mix535/1')/str(s)
digest,opts,out = json.loads((path/'validated').read_text())
assert digest==(p/'ready').read_text() and not out[2] and out[4]==12
ref = unpack((p/'reference').read_text())
observed = unpack(out[-1])
assert len(ref)==456 and len(observed)==480
print('emitted payload differences',np.sum(observed[:len(ref)]!=ref),
      'marker differences in emitted prefix',np.sum(observed[456:]!=marker[:24]))
for i in (11,12):
    raw = np.fromfile(path/f'resume.{i}',count=127)
    passes = raw[7:].astype(int).reshape(3,40)
    assert raw[0]==i
    if i==11:
        np.testing.assert_array_equal(passes[2],observed[440:])
        print('partial payload errors',(passes[:,:16]!=ref[440:]).sum(1))
        errors = passes[:,16:]!=marker[:24]
    else:
        assert raw[5]<.25
        errors = passes[:,:8]!=marker[24:]
    print(i,'emitted' if i<out[4] else 'not emitted','quality',round(raw[5],6),
          'marker errors by pass',errors.sum(1))
