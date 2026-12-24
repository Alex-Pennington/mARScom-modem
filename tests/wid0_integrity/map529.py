# SPDX-License-Identifier: GPL-3.0-or-later
"""Map complete, partial and uncovered payload separately before scoring labels."""
from types import SimpleNamespace
from trace529 import np, names, marker, unpack, root, json, targets
from audit525 import matrix, fit, validate


def grid(seed,name,i):
    data = np.fromfile(root/str(seed)/f'{name}.{i}')
    index,lag,start,guard,n = map(int,data[:5])
    assert index==i
    y = data[127:127+6*n].view(complex).reshape(3,n)
    bank = np.zeros((40,4,2,n),complex)
    pos = 127+6*n
    for row in bank.reshape(-1,n):
        begin,length = map(int,data[pos:pos+2])
        pos += 2
        row[begin:begin+length] = data[pos:pos+2*length].view(complex)
        pos += 2*length
    assert pos==len(data)
    return SimpleNamespace(y=y,bank=bank,start=start,guard=guard,step=96,lag=lag)


def read(seed):
    path = root/str(seed)
    _,_,_,digest,rows = json.loads((path/'receiver').read_text())
    traces = {}
    for name,row in zip(names,rows):
        blocks = []
        for i in range(row[4]):
            meta = np.fromfile(path/f'{name}.{i}',count=127)
            assert meta[0]==i
            blocks.append(meta[7:].astype(int).reshape(3,40))
        trace = np.hstack(blocks) if blocks else np.empty((3,0),int)
        payload = unpack(row[-1])
        np.testing.assert_array_equal(trace[2,:len(payload)],payload)
        if row[2]:
            assert row[3]==len(payload)
            np.testing.assert_array_equal(trace[2,row[3]:row[3]+32],marker)
        traces[name] = trace
    return digest,rows,traces


def word(bits):
    assert len(bits)==40
    return int(np.roll(bits,-6) @ (1<<np.arange(40)))


def scores(z,bits):
    X = matrix(z,word(bits))[:,:2 if z.lag else 1]
    return np.array([fit(z,X).max(), -validate(z,X,X.shape[1]).sum()])


def margins(seed,traces,end):
    # Compare both proposals on each grid with its own measured path delay.
    # Also hold the nonpayload suffix fixed to separate marker evidence.
    base, pooled = (traces[k][2] for k in names[:2])
    for start in range(0,min(end,len(base)),40):
        i = start//40
        n = min(40,end-start)
        a,b = base[start:start+40],pooled[start:start+40]
        if np.array_equal(a[:n],b[:n]):
            continue
        for name in names:
            if traces[name].shape[1]<start+40:
                continue
            z = grid(seed,name,i)
            raw = scores(z,b)-scores(z,a)
            same = scores(z,b)-scores(z,np.r_[a[:n],b[n:]]) if n<40 else raw
            print('wave',i,name,z.lag,'raw',np.round(raw*1000,3),
                  'common suffix',np.round(same*1000,3))


def counts(mask):
    return [int(mask[j:j+40].sum()) for j in range(0,len(mask),40)]


def compare(seed):
    digest,rows,traces = read(seed)
    print('case',seed,digest[:16])
    assert all(rows[1][:3])
    end = rows[1][3]
    pooled = traces['pooled'][2]
    for name,trace in traces.items():
        stop = min(trace.shape[1],end)
        width = min(32,max(0,trace.shape[1]-end))
        print(name,'uncovered',end-stop,'delta',counts(trace[2,:stop]^pooled[:stop]),
              'marker coverage',width,'pass disagreements at tail and marker')
        for label,bits in zip(['first','refined','final'],trace):
            tail = bits[end//40*40:stop]^pooled[end//40*40:stop]
            print(label,'tail',np.flatnonzero(tail),'marker',
                  np.flatnonzero(bits[end:end+width]^marker[:width]),
                  'payload vs pooled',counts(bits[:stop]^pooled[:stop]))
    margins(seed,traces,end)
    print('veto choices',cross(rows),flush=True)
    truth = unpack((root/str(seed)/'reference').read_text())
    assert end==len(truth)
    for name,trace in traces.items():
        stop = min(end,trace.shape[1])
        print('audit',name,counts(trace[2,:stop]^truth[:stop]))


def cross(rows):
    stock,pool,early,late = rows
    assert all(pool[:3]) and not stock[2]
    full = pool[3]//40*10
    complete = len(stock[-1])>=full and stock[-1][:full]==pool[-1][:full]
    triple = all(row[:5]==pool[:5] and row[-1]==pool[-1] for row in [early,late])
    # Report hypothetical acceptance. Uncovered output remains diagnostic.
    return {'pooled':True,'covered and equal':complete,'three':triple,'both':complete and triple}


if __name__=='__main__':
    for _,_,seed,_ in targets():
        compare(seed)
