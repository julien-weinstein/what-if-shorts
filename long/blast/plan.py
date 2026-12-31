"""Shares the frames out: plan_a = every 6th frame of each shot (looked at first), plan_b = the rest.   python3 long/blast/plan.py"""
import sys, json; sys.path.insert(0, 'gpu'); import nbfilm as F
WHO = dict(chi=(1, 8), par=(2,), dxb=(4, 9), per=(5,), lev=(6,), sfo=(6,), eve=(7,), jet=(7,), giz=(3,), tun=(2,), sr=(5,))
A = {str(i): [] for i in range(1, 10)}
for s in F.shots():
    w = WHO.get(s['set'])
    if w: [A[str(w[j % len(w)])].append([s['i0'] + k] * 2) for j, k in enumerate(range(0, s['n'], 6))]
json.dump(A, open('long/blast/plan_a.json', 'w')); print({k: len(v) for k, v in A.items()})
