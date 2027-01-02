#!/bin/bash
# All finished frames into out/sb/h/g, newer versions of a shot on top.   bash long/saber/assemble.sh
cd /home/user/what-if-shorts; T=out/sb/h/all; mkdir -p $T out/sb/h/g; for j in town earth streetd things3 rest2 rest3; do bash long/saber/gather.sh $j $T/$j 1 2 3 4 5 6 7 8 9 2>/dev/null | tail -1; done
python3 - <<'P'
import sys, os; sys.path.insert(0, 'gpu'); import thfilm as F; J = dict(star='town', throw='town', drop='town', iowa='town', table='things1', car='cars', street='streetd', cut='earth', bang='bang', bridge='things3'); m = {}
os.system('rm -f out/sb/h/g/*.jpg')
for s in F.shots():
    j = {'bridge_0': 'things1', 'through_0': 'earth2', 'turned_0': 'earth2', 'throw_0': 'throw2'}.get(s['id'], J.get(s['set']))
    for n in range(s['i0'], s['i0'] + s['n']):
        p = f'out/sb/h/g2/{n:05d}.jpg'; q = p if s['set'] == 'tower' or s['id'] in ('car_1', 'normal_0', 'normal_1', 'bridge_0') or os.path.exists(p) else f'out/sb/h/all/{j}/{n:05d}.jpg'
        r = next((v for v in (f'out/sb/h/all/rest2/{n:05d}.jpg', f'out/sb/h/all/rest3/{n:05d}.jpg') if os.path.exists(v)), '-'); q = r if os.path.exists(r) and q != p else q
        if s['id'] in ('throw_0', 'through_0', 'turned_0') and q != r: q = '-'
        if os.path.exists(q): os.link(q, f'out/sb/h/g/{n:05d}.jpg')
        else: m[s['id']] = m.get(s['id'], 0) + 1
print('missing', sum(m.values()), m)
P
