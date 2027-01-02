"""Clouds of dust for long-form #20, given as density on a grid, lit by sun and sky with their own shadow (the marcher of gpu/oxlook.py)."""
import numpy as np, oxlook as O
def lay(I, z, e, g, fov, den, lo, h, k, sund, sun, sky, alb=.45, L=40., T=None, aS=.75, e0=.03, tmax=6000., stp=.8, lift=None):      # lift = how far the fine structure has been carried (m, 3)
    H, W = I.shape[:2]; n = tuple((q // 2) for q in den.shape); d = np.zeros((3, *n), 'f4')
    if lift is not None: [d.__setitem__(a, np.float32(lift[a])) for a in range(3)]
    q = dict(T=np.full(den.shape, 290, 'f4') if T is None else T.astype('f4'), so=den.astype('f4'), h=float(h), lo=np.array(lo, float), d0=d, d1=d, wt=1., cyc=np.zeros(2)); F, a = O.view(q, np.array(e, float), np.array(g, float), fov, W, H, k, dep=np.minimum(z, 1e8).astype('f4'), sund=sund, sun=sun, sky=sky, alb=alb, L=L, aS=aS, e0=e0, tmax=tmax, stp=stp); return I * (1 - a[..., None]) + F
