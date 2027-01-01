"""Shares out the frames that are missing in FOLDER over the helpers by estimated time: python3 long/loud/plan.py NAME FOLDER HELPERS [SETS..]      writes long/loud/plan_NAME.json"""
import sys, json, os; sys.path.insert(0, 'gpu'); import lzfilm as F
COST = dict(city=38, roof=24, normal=9, crowd=9, cups=9, dead=5, lobby=6, knob=2, wave=2, air=11, forty=2, isle=2, tsar=2, coast=2, dino=3, bare=1); START = 70
name, d, hs = sys.argv[1:4]; hs = hs.split(','); only = sys.argv[4:]; J = [(s['set'], s['i0'] + k) for s in F.shots() for k in range(s['n']) if (not only or s['set'] in only) and not os.path.exists(f"{d}/{s['i0'] + k:05d}.jpg")]
J.sort(key=lambda q: (sorted(COST, key=lambda x: -COST[x]).index(q[0]), q[1])); tot = sum(COST[a] for a, _ in J); P = {h: [] for h in hs}; load = dict.fromkeys(hs, 0.); i = 0; goal = tot / len(hs); h = 0
for a, n in J:
    if load[hs[h]] >= goal * 1.0 and h < len(hs) - 1: h += 1
    x = P[hs[h]]; load[hs[h]] += COST[a]
    if x and x[-1][1] == n - 1: x[-1][1] = n
    else: x.append([n, n])
json.dump(P, open(f'long/loud/plan_{name}.json', 'w')); print(len(J), 'frames', {h: f'{sum(b - a + 1 for a, b in v)} frames, {load[h] / 60:.0f} min' for h, v in P.items()})
