# how much breaks in every step of every stage (for the loudness of the destruction sounds) -> act.npz
import numpy as np, glob, sys; R = {}
for t in 'h4 h12 fl st pw dt mg g4 r2 r3 r4 r5 r6'.split():
    L = f'/w/v/bt/{t}' + ('g' if t in ('h4', 'h12', 'r2', 'r3') else '') + '/L'; c = np.load(L + '/city.npz'); m = c['Z'].prod(1); f = sorted(q for q in glob.glob(L + '/[0-9]*.npz')); o = np.load(f[-1])['off']; FT = float(c['meta'][0]); k = np.clip((o / FT).astype(int), 0, len(f) - 1); a = np.zeros(len(f)); np.add.at(a, k[o >= 0], m[o >= 0]); R[t] = a; print(t, len(f), a.sum())
np.savez('/w/act.npz', **R)
