"""Shares out again what is still missing in out/nb/f: python long/blast/plan2.py NAME '{"par": {"2": 250, "1": 60}, ..}'"""
import sys, json, os; sys.path.insert(0, 'gpu'); import nbfilm as F
P = {str(i): [] for i in range(10)}
for q, sh in json.loads(sys.argv[2]).items():
    f = [s['i0'] + k for s in F.shots() if s['set'] == q and s['id'] != 'eve_2' for k in range(s['n']) if not os.path.exists(f"out/nb/f/{s['i0'] + k:05d}.jpg")]; t = sum(sh.values()); a = c = 0; print(q, len(f))
    for h, n in sh.items():
        c += n; b = round(len(f) * c / t); part = f[a:b]; a = b; i = 0
        while i < len(part):
            j = i
            while j + 1 < len(part) and part[j + 1] == part[j] + 1: j += 1
            P[h].append([part[i], part[j]]); i = j + 1
json.dump(P, open(f'long/blast/plan_{sys.argv[1]}.json', 'w')); print({k: sum(b - a + 1 for a, b in v) for k, v in P.items()})
