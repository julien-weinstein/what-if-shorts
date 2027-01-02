"""Frames of the second version that stay as they were -> out/sb/h/v3 under their new numbers.   python3 long/saber/reuse.py"""
import sys, os, json; sys.path.insert(0, 'gpu'); import sbfilm as F
old = {s['id']: s for s in json.load(open('long/saber/v2shots.json'))}; os.makedirs('out/sb/h/v3', exist_ok=True); n = 0
for s in F.shots():
    o = old.get(s['id'])
    if not o or s['n'] > o['n'] + 2 or any(o[k] != s[k] for k in ('a', 'b', 'f0', 'rate', 'set')): print('to draw', s['id'], s['n']); continue
    for k in range(s['n']):
        p, q = f"out/sb/h/g/{o['i0'] + min(k, o['n'] - 1):05d}.jpg", f"out/sb/h/v3/{s['i0'] + k:05d}.jpg"; os.path.exists(q) or os.link(p, q); n += 1
print('kept', n, 'of', sum(s['n'] for s in F.shots()))
