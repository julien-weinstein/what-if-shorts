#!/bin/bash
# All finished frames into out/sb/h/g.   bash long/saber/assemble.sh
cd /home/user/what-if-shorts; T=out/sb/h/in; mkdir -p $T out/sb/h/g; for j in main b c d e; do bash long/saber/gather.sh $j $T/$j 1 2 3 4 5 6 7 8 9 2>/dev/null | tail -1; done
python3 - <<'P'
import sys, os; sys.path.insert(0, 'gpu'); import sbfilm as F; m = {}; os.system('rm -f out/sb/h/g/*.jpg')
for s in F.shots():
    for n in range(s['i0'], s['i0'] + s['n']):
        q = next((p for p in ([f'out/sb/h/in/{j}/{n:05d}.jpg' for j in ('e', 'own', 'd', 'c', 'b', 'main')][:1 if s['id'] == 'fall_1' else 5 if s['set'] in ('slam', 'fuji') else 6]) if os.path.exists(p)), None)      # the canyon of the first job was replaced
        if q: os.link(q, f'out/sb/h/g/{n:05d}.jpg')
        else: m[s['id']] = m.get(s['id'], 0) + 1
print('missing', sum(m.values()), m)
P
