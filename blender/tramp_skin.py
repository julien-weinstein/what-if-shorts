# The elephant's skin: a smooth surface over the jointed capsules of tramp_sim.py, with each point tied to the nearest body parts.   python3 blender/tramp_skin.py -> out/tr/elephant_skin.npz
import sys; sys.path[:0] = ['blender']; import numpy as np, mujoco, tramp_sim as S; from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter
m = mujoco.MjModel.from_xml_string(S.world('elephant', S.TR['strong'])); d = mujoco.MjData(m); d.qpos[:3] = 0; d.qpos[3:7] = [1, 0, 0, 0]; mujoco.mj_forward(m, d); nm = [m.body(i).name for i in range(m.nbody)]
h = .045; lo, hi = np.array([-2.4, -1.7, -2.6]), np.array([3.0, 1.7, 1.9]); ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; Q = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype('f4'); D = np.full(Q.shape[:3], 9., 'f4'); per = {}
for i in range(m.ngeom):
    b = m.geom_bodyid[i]
    if b == 0: continue
    q = (Q - d.geom_xpos[i].astype('f4')) @ d.geom_xmat[i].reshape(3, 3).astype('f4'); s = m.geom_size[i]; n = nm[b]
    if m.geom_type[i] == 3:
        r = s[0]; k = .16 if n in ('torso', 'head') or n[:3] == 'leg' else .07
        if n == 'torso' and s[0] > .8: q = q * np.float32([.94, 1.0, 1.]);
        if n[:4] == 'shin': r = s[0] * (1 + .16 * np.clip((-q[..., 2] - .1) / .3, 0, 1))      # broad feet
        z = np.clip(q[..., 2], -s[1], s[1]); e = np.sqrt(q[..., 0] ** 2 + q[..., 1] ** 2 + (q[..., 2] - z) ** 2) - r
        if n[:4] == 'shin': e = np.maximum(e, -(q[..., 2] + s[1] + r * .55))
    else: k = .05; p = q / np.float32([.055, s[1], s[2]]); e = (np.sqrt((np.abs(p) ** 2.4).sum(-1)) ** .83 - 1) * .05      # ears: thin rounded flaps
    if n == 'head' and s[0] < .1: per.setdefault('tusk', []).append((d.geom_xpos[i].copy(), d.geom_xmat[i].copy(), s.copy())); continue      # tusks are drawn on their own
    per[b] = np.minimum(per.get(b, np.float32(9.)), e); a = np.clip(.5 + .5 * (D - e) / k, 0, 1); D = D * (1 - a) + e * a - k * a * (1 - a)
V, F, _, _ = marching_cubes(gaussian_filter(D, .6), 0., spacing=(h,) * 3); V += lo; B = [b for b in per if b != 'tusk']; I = np.clip(np.round((V - lo) / h).astype(int), 0, np.array(D.shape) - 1); E = np.stack([per[b][tuple(I.T)] for b in B], 1); w = np.exp(-np.clip(E - E.min(1)[:, None], 0, 9) / .085); w[w < .02] = 0; w /= w.sum(1)[:, None]
Rb, pb = d.xmat.reshape(-1, 3, 3), d.xpos; L = np.stack([(V - pb[b]) @ Rb[b] for b in B], 1); sk = np.stack([np.concatenate([p + np.array(R).reshape(3, 3) @ [0, 0, z] for z in (-s[1], s[1])]) for p, R, s in per['tusk']])
np.savez('out/tr/elephant_skin.npz', F=F[:, ::-1], V=V, L=L.astype('f4'), w=w.astype('f4'), B=np.array(B) - 1, tusk=sk, headp=pb[nm.index('head')], head=nm.index('head') - 1); print('skin', len(V), len(F), 'bodies', len(B), V.min(0).round(2), V.max(0).round(2))
