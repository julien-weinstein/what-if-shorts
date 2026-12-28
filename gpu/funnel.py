"""What a tornado looks like, from nado.py's wind: cloud where the air is thin enough for water to condense (same height rule as the cloud base), dirt lifted near the strongest wind, burning gas carried round and up.
   volumes(F, R, t, fire, ...) -> dict of grids for wview.Fog-like volumes.   python gpu/funnel.py shape   prints funnel widths;   python gpu/funnel.py test OUT F:R:fire ..   draws them"""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']
import numpy as np; from scipy.ndimage import gaussian_filter, map_coordinates
fuj = lambda F: 14.1 * (F + 2) ** 1.5 * .44704; TOP = math.sqrt(1.25); P0 = 101325.; Hs = 8400.
def cond_r(F, R, z, base):      # radius inside which cloud forms: dip at height z must reach the pressure of the cloud base
    V = fuj(F) / TOP; need = np.log(1.) + np.maximum(base - np.asarray(z, float), 1e-3) / Hs; x2 = 2 * V * V / 82656. / need - 1; return R * np.sqrt(np.maximum(x2, 0))
_N = {}
def cnoise(n=96, seed=0, beta=3.2):      # tiling cloud noise, values about -1..1
    if (n, seed, beta) not in _N:
        r = np.random.default_rng(seed); k = np.fft.fftfreq(n) * n; q = np.sqrt(k[:, None, None] ** 2 + k[None, :, None] ** 2 + k[None, None, :] ** 2); q[0, 0, 0] = 1; a = np.fft.ifftn(np.fft.fftn(r.normal(size=(n,) * 3)) * np.where(q < 2, 0, q ** (-beta / 2))).real; _N[(n, seed, beta)] = (a / a.std() / 2).astype('f4')
    return _N[(n, seed, beta)]
def swirl(X, Y, Z, V, R, t, cell, seed=0, T=1.6):      # noise carried by the flow: two copies that take turns, so the shear never winds it up into threads
    r = np.hypot(X, Y); th = np.arctan2(Y, X); x = r / R; om = V * 2 / (1 + x * x) / R; w = .5 * V * 2 / (1 + x * x) ** 2; o = 0; T = T * 2 * math.pi * R / V / 2; N = cnoise(seed=seed); n = N.shape[0]
    for k in (0, .5):
        ph = (t / T + k) % 1; a = (ph - .5) * T; h = th - om * a; c = np.stack([r * np.cos(h) / cell + 31 * k + 7 * math.floor(t / T + k), r * np.sin(h) / cell, (Z - w * a) / cell]) % n; o = o + map_coordinates(N, c, order=1, mode='grid-wrap') * (1 - abs(2 * ph - 1)) / math.sqrt(max(1e-3, ph ** 2 + (1 - ph) ** 2) if False else 1.)
    return o
def volumes(F, R, t, fire=0., base=700., half=None, top=None, n=150, dirt=1., seed=0):      # fire 0..1: how much of the funnel burns
    V = fuj(F) / TOP; half = half or max(3.2 * R, 1.25 * float(cond_r(F, R, .75 * base, base))); top = top or base * 1.02; h = 2 * half / n; nz = max(24, int(top / h)); g = (np.arange(n) + .5) * h - half; z = (np.arange(nz) + .5) * h; X, Y, Z = np.meshgrid(g, g, z, indexing='ij'); lean = .10 * R * np.sin(Z / (1.7 * R) - .5 * t); X = X - lean; r = np.hypot(X, Y)
    s1 = swirl(X, Y, Z, V, R, t, max(h * 1.5, R / 14), seed); s2 = swirl(X, Y, Z, V, R, t, max(h, R / 34), seed + 1); q = s1 + .45 * s2
    rc = np.minimum(cond_r(F, R, Z, base), half * .93); e = np.clip((rc * (1 + .16 * q) - r) / (.10 * R + .06 * rc), 0, 1); cloud = e * e * (3 - 2 * e) * (rc > .05 * R)
    x = r / R; hd = R * (.35 + .10 * F ** .5); dust = np.exp(-((x - 1.15) / .55) ** 2) * np.exp(-Z / hd) * np.clip(.65 + .9 * q, 0, 2) * dirt
    G = dict(cloud=cloud, dust=dust)
    if fire > 0:      # burning gas rides the updraft just inside the strongest wind; it burns out with height unless there is a lot of it
        hf = top * (.12 + 1.1 * fire); f = np.exp(-((x - .85) / .42) ** 2) * np.clip(1.15 - Z / hf, 0, 1) ** .6 * np.clip(.25 + 1.5 * q + .5 * fire, 0, 1.6); G['fire'] = f * min(1., 2 * fire); G['temp'] = 1000 + 1000 * np.clip(f, 0, 1.1)
    lo = np.array([-half, -half, 0.]); w = np.clip((half - np.maximum(np.abs(X + lean), np.abs(Y))) / (.12 * half), 0, 1); return {k: (v if k == 'temp' else v * w).astype('f4') for k, v in G.items()}, h, lo
if __name__ == '__main__':
    if sys.argv[1] == 'shape':
        for F, R, b in ((1, 25, 700), (3, 100, 700), (5, 300, 700), (7, 750, 1000), (9, 2000, 1200), (12, 6000, 1500)): print(f'F{F} strongest wind at {R} m: cloud funnel radius ' + ', '.join(f'{int(b * u)} m up {float(cond_r(F, R, b * u, b)):.0f} m' for u in (0, .25, .5, .75, .95)))
    else:
        from bkit import *; import bpy, time; from bview import start; import wview as WV
        out = sys.argv[2]; os.makedirs(out, exist_ok=True); sc, co = start('40', '8'); grey = WV.grey(9, 215); WV.flat('g', WV.solid2('field', (.09, .10, .035), 30.), -60000, -60000, 60000, 60000); fog = WV.Fog(1., (.30, .22, .15)); fog.m['cloud'] = fog.m['fog']
        for a in sys.argv[3:]:
            F, R, fi = map(float, a.split(':')); t0 = time.time(); G, h, lo = volumes(F, R, 3.7, fi, base=max(700., 2.2 * R)); fog.clear(); u = 1 / h; b = max(700., 2.2 * R); d = 3.4 * max(R, b * .45)
            fog.put(dict(density=G['cloud'] * 9 / R), 'cloud', h, lo); fog.put(dict(density=G['dust'] * 5 / R), 'dust', h, lo)
            if fi > 0: fog.put(dict(density=G['fire'] * 6 / R, temperature=G['temp'] * 1.6), 'glow', h, lo)
            aim(co, dict(eye=(-.55 * d, -d, .035 * d), tgt=(0, 0, .40 * b), fov=62), 1); aim(co, dict(eye=(-.55 * d, -d, .035 * d), tgt=(0, 0, .40 * b), fov=62), 2); sc.frame_set(1); sc.render.filepath = f'{out}/F{int(F)}_{int(R)}_{int(fi * 10)}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', a, round(time.time() - t0, 1), flush=True)
