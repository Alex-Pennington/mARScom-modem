import json,glob,sys
for f in sys.argv[1:]:
    for l in open(f):
        if l[0]=='{':
            r=json.loads(l); print(r['run'],r['blocks'],r['lost'],r['retried'],[(b[0],b[1]) for b in r['lost_blocks']],r['rescued_blocks'],{k:v[:3] for k,v in r.items() if k.endswith('both')})
