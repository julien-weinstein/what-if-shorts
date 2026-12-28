# Only what the film needs from the rides, small enough to send along with a job: python3 gpu/rpack.py -> out/csp
import sys, os, glob, shutil; sys.path[:0] = ['gpu']; import numpy as np, rfilm as F, build as B
shutil.rmtree('out/csp', ignore_errors=True); need = {'r305': {0}, 'r529': {0}}
for s in F.S:
    if s[1][0] == 'r' and s[1] != 'r529p': need.setdefault(s[1], {0}).update(range(s[2], s[2] + round(s[3] * 30) + 2))
for k, I in need.items():
    o = 'out/csp/' + k; os.makedirs(o); G = dict(np.load(f'out/cs/{k}/geo.npz')); L = sorted(glob.glob(f'out/cs/{k}/[0-9]*.npz')); nf = len(L); assert max(I) < nf, (k, max(I), nf); st = B.NAMES.index('steel'); q = (G['mat'][G['ja']] == st) & (G['mat'][G['jb']] == st); r = np.random.default_rng(2); on0 = None; P = dict(f=[], p=[], v=[], l=[])
    for f, p in enumerate(L):
        z = np.load(p); on = np.unpackbits(z['on'])[:len(G['ja'])].astype(bool)
        if on0 is not None:
            for j in np.nonzero(on0 & ~on & q)[0]: a, b = G['ja'][j], G['jb'][j]; u = .5 * (z['v'][a] + z['v'][b]); sp = 4 + .22 * np.linalg.norm(z['v'][a] - z['v'][b]) + .1 * np.linalg.norm(u); P['f'].append(f); P['p'].append(.5 * (z['x'][a] + z['x'][b]) + r.normal(0, .15, (34, 3))); P['v'].append(u * .7 + r.normal(0, sp, (34, 3))); P['l'].append(r.uniform(.15, .8, 34))
        on0 = on
        if f in I: np.savez_compressed(f'{o}/{f:04d}.npz', x=(np.round(z['x'] * 512) / 512).astype('f4'), q=(np.round(z['q'] * 1024) / 1024).astype('f2'))
    np.savez_compressed(o + '/sparks.npz', f=np.array(P['f'], 'i4'), **{c: np.concatenate(P[c]).astype('f4') if P[c] else np.zeros((0, 3), 'f4') for c in 'pvl'}); np.savez_compressed(o + '/geo.npz', nf=nf, **G); print(k, len(I), 'frames', nf, 'in all, sparks', len(P['f']), round(sum(os.path.getsize(x) for x in glob.glob(o + '/*')) / 1e6, 1), 'MB')
