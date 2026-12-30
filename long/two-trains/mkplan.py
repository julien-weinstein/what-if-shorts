"""Shares the missing frames by time.   python3 long/two-trains/mkplan.py NAME KEEP HELPERS BUDGETHOURS     KEEP: helpers still busy with their own list (share.txt), whose tails are handed out; HELPERS: the free ones, 0 = this machine (gets the air views first)"""
import sys, os, json; sys.path[:0] = ['gpu']; import t2film as F, t2shoot as T
nm, keep, free = sys.argv[1], [x for x in sys.argv[2].split(',') if x], sys.argv[3].split(','); cost = lambda s: 3. if s['set'] == 'map' or s['set'][0] == 'z' else 14. if s['set'][0] == 't' else 33.
A = sorted([(s, k) for s in F.shots() for k in range(s['n'])], key=T.key); miss = lambda p: not os.path.exists(f"out/tt/full/{p[0]['i0'] + p[1]:05d}.jpg"); M = [p for p in A if miss(p)]; tot = sum(cost(p[0]) for p in M); bud = tot / (len(keep) + len(free)); print('hours each', round(bud / 3600, 2), 'frames', len(M))
own = {}; sh = {l.split()[0]: l.split('|')[-1].strip().replace(' ', '') for l in open('long/two-trains/share.txt')}; K = set(); num = lambda p: p[0]['i0'] + p[1]
for h in keep:
    t = 0
    for p in sorted(T.share(A, sh[h]), key=T.key):
        if miss(p) and t < bud: t += cost(p[0]); K.add(num(p))
R = [p for p in M if num(p) not in K]; air = lambda p: p[0]['set'] == 'map' or p[0]['set'][0] == 'z'; O = {}
R = [p for p in R if air(p)] + [p for p in R if not air(p)] if free[0] == '0' else R; left = sum(cost(p[0]) for p in R) / len(free); i = 0; t = 0.
for p in R:
    if t >= left * (i + 1) and i < len(free) - 1: i += 1
    O.setdefault(free[i], []).append(num(p)); t += cost(p[0])
P = {}
for h, X in O.items():
    X.sort(); r = []
    for x in X:
        if r and r[-1][1] == x - 1: r[-1][1] = x
        else: r.append([x, x])
    P[h] = r; c = {}; [c.__setitem__(p[0]['set'], c.get(p[0]['set'], 0) + 1) for p in R if num(p) in set(X)]; print(h, len(X), c)
json.dump(P, open(f'long/two-trains/plan_{nm}.json', 'w'))
