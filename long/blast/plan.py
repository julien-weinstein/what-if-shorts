"""Shares the frames out: plan_b.json = {helper: [[first, last], ..]}. 0 = the main machine.   python long/blast/plan.py"""
import sys, json, os; sys.path.insert(0, 'gpu'); import nbfilm as F
SHARE = dict(chi={1: 1, 8: 1}, par={2: 285, 1: 83, 8: 82}, dxb={4: 1, 9: 1}, per={5: 196, 4: 100, 9: 100}, lev={6: 194, 4: 40, 9: 40, 5: 20}, sfo={6: 1, 7: 1}, tun={1: 1, 8: 1}, sr={5: 1}, eve={7: 1}, jet={7: 1}, giz={3: 338, 0: 100}, ny={0: 1}, air={0: 1}, globe={0: 1})
P = {str(i): [] for i in range(10)}; R = {}
for q, sh in SHARE.items():
    f = [s['i0'] + k for s in F.shots() if s['set'] == q for k in range(s['n']) if not (q == 'eve' and os.path.exists(f"out/nb/f/{s['i0'] + k:05d}.jpg"))]; t = sum(sh.values()); a = 0; c = 0; R[q] = []
    for h, n in sh.items():
        c += n; b = round(len(f) * c / t); part = f[a:b]; a = b; i = 0
        while i < len(part):
            j = i
            while j + 1 < len(part) and part[j + 1] == part[j] + 1: j += 1
            P[str(h)].append([part[i], part[j]]); i = j + 1
json.dump(P, open('long/blast/plan_b.json', 'w')); print({k: sum(b - a + 1 for a, b in v) for k, v in P.items()})
if __name__ == '__main__': pass
