"""Independent backwards check using impulse responses and post-hoc truth."""
import sys
from check683 import rival, read, require

# Current and previous inputs, most recent first, from viterbi.h.
A = (0,2,3,5,6)
B = (0,1,2,3,6)


def backward(u):
    # A six-bit history has the most recent bit at its low end.
    tail = {}
    candidates = []
    for j in reversed(range(len(u)//2)):
        prev = {}
        for state in range(64):
            for bit in (0,1):
                if not state and not bit:
                    continue
                taps = state*2+bit
                nxt = taps % 64
                if nxt and nxt not in tail:
                    continue
                x = sum(taps>>k & 1 for k in A)%2
                y = sum(taps>>k & 1 for k in B)%2
                cost = u[2*j]*x+u[2*j+1]*y
                rest,end,path = tail[nxt] if nxt else (0,j,())
                item = (cost+rest,end,((j,) if bit else ())+path)
                if not state:
                    if j<90:
                        candidates.append((item[0],j,end,item[2]))
                elif state not in prev or item<prev[state]:
                    prev[state] = item
        tail = prev
    return min(candidates)


def audit(r):
    b = r['blocks'][7]
    u = b['signed']
    score,start,end,path = backward(u)
    require((score,start,end)==rival(u) and path[0]==start and path[-1]+6==end,'path')
    for k in (A,B):
        require(max(path)+max(k)<146,'unknown tail')
    toggles = set()
    for j in path:
        for i,poly in enumerate((A,B)):
            toggles.symmetric_difference_update(2*(j+k)+i for k in poly)
    require(sum(u[j] for j in toggles)==score,'direct metric')
    # Truth first enters here. Only evaluate differences on the emitted bytes.
    errors = set(b['bits'])
    changed = {630+j for j in path if j<90}
    return score,len(errors),len(errors^changed),len(path)-len(changed)


if __name__=='__main__':
    for r in read(sys.argv[1]):
        print(r['seed'],r['task'].split('-')[-1],r['label'],*audit(r))
