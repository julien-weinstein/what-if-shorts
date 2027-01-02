"""Shares out the frames that are missing in FOLDER over the helpers by estimated time: python3 long/saber/plan.py NAME FOLDER HELPERS [SETS..]   env STEP=15 for a thin first look,      writes long/saber/plan_NAME.json"""
import sys, json, os; sys.path.insert(0, 'gpu'); import sbfilm as F
COST = dict(fruit=9, knight=10, car=9, room=10, ship=12, wood=16, hk=17, fuji=30, slam=20, iss=8, italy=2.5, earth=5, street=8, fair=14, site=10, power=10, port=9, jam=13, canyon=6, florida=6, alps=8, sats=5, mars=4); START = 70
name, d, hs = sys.argv[1:4]; hs = hs.split(','); only = sys.argv[4:]; J = [(s['set'].split(':')[0], s['i0'] + k) for s in F.shots() for k in range(s['n']) if (s['i0'] + k) % int(os.environ.get('STEP', 1)) == 0 and s['id'] not in os.environ.get('SKIP', '').split(',') and (not only or s['set'].split(':')[0] in only) and not os.path.exists(f"{d}/{s['i0'] + k:05d}.jpg")]
J.sort(key=lambda q: (sorted(COST, key=lambda x: -COST[x]).index(q[0]), q[1])); tot = sum(COST[a] for a, _ in J); P = {h: [] for h in hs}; load = dict.fromkeys(hs, 0.); i = 0; goal = tot / len(hs); h = 0
for a, n in J:
    if load[hs[h]] >= goal * 1.0 and h < len(hs) - 1: h += 1
    x = P[hs[h]]; load[hs[h]] += COST[a]
    if x and x[-1][1] == n - 1: x[-1][1] = n
    else: x.append([n, n])
json.dump(P, open(f'long/saber/plan_{name}.json', 'w')); print(len(J), 'frames', {h: f'{sum(b - a + 1 for a, b in v)} frames, {load[h] / 60:.0f} min' for h, v in P.items()})
