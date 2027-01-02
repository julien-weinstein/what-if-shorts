"""Shares out the frames that are missing in FOLDER over the helpers by estimated time: python3 long/hammer/plan.py NAME FOLDER HELPERS [SETS..]   env STEP=15 for a thin first look,      writes long/hammer/plan_NAME.json"""
import sys, json, os; sys.path.insert(0, 'gpu'); import thfilm as F
COST = dict(star=30, throw=32, drop=30, iowa=30, street=14, bridge=14, tower=14, car=12, table=10, cut=6, bang=6); START = 70
name, d, hs = sys.argv[1:4]; hs = hs.split(','); only = sys.argv[4:]; J = [(s['set'], s['i0'] + k) for s in F.shots() for k in range(s['n']) if (s['i0'] + k) % int(os.environ.get('STEP', 1)) == 0 and s['id'] not in os.environ.get('SKIP', '').split(',') and (not only or s['set'] in only) and not os.path.exists(f"{d}/{s['i0'] + k:05d}.jpg")]
J.sort(key=lambda q: (sorted(COST, key=lambda x: -COST[x]).index(q[0]), q[1])); tot = sum(COST[a] for a, _ in J); P = {h: [] for h in hs}; load = dict.fromkeys(hs, 0.); i = 0; goal = tot / len(hs); h = 0
for a, n in J:
    if load[hs[h]] >= goal * 1.0 and h < len(hs) - 1: h += 1
    x = P[hs[h]]; load[hs[h]] += COST[a]
    if x and x[-1][1] == n - 1: x[-1][1] = n
    else: x.append([n, n])
json.dump(P, open(f'long/hammer/plan_{name}.json', 'w')); print(len(J), 'frames', {h: f'{sum(b - a + 1 for a, b in v)} frames, {load[h] / 60:.0f} min' for h, v in P.items()})
