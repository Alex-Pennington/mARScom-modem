"""Post-hoc only. Is the reference locally optimal under fixed soft inputs?"""
import sys
from check683 import rival, read, require
from verify683 import backward, A, B


def orient(u, diff):
    # diff is in absolute input-bit coordinates. Include the six carry bits
    # in the released record so the first two coded values use the right state.
    out = []
    for j in range(630,720):
        for taps in (A,B):
            val = u[len(out)]
            out.append(-val if sum(j-k in diff for k in taps)%2 else val)
    return out


def check(r):
    b = r['blocks'][7]
    require(b['before_finish'] and (b['offset'],b['end'])==(78,90),'record')
    errors = set(b['bits'])
    require(all(624<=i<720 for i in errors),'range')
    u = b['signed'][:180]
    reference = orient(u, errors)
    require(orient(reference, errors)==u,'involution')
    cost,lo,hi,bits = backward(reference)
    require((cost,lo,hi)==rival(reference),'reference rival')
    alt = {630+x for x in bits}
    require(630<=min(alt)<=max(alt)<=713,'closure')
    # Directly compare the metrics of the reference and the rival, both
    # expressed as deviations from the actual emitted hard decisions.
    other = orient(u,errors^alt)
    require(sum(reference)-sum(other)==2*cost,'metric witness')
    return cost,630+lo,630+hi,len(bits)


if __name__=='__main__':
    for path in sys.argv[1:]:
        for r in read(path):
            b = r['blocks'][7]
            print(r['seed'],r['task'].split('/')[-1],r['label'],int(b['passed']),
                  len(b['bits']),*check(r))
