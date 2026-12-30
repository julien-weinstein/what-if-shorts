"""Bakes the country that the 70 km plane lands on: fields, woods, rivers, a coast and seven cities.   python gpu/jmap.py -> out/jj/map.png, 600 km on a side, x -300..300, y -200..400 km"""
import numpy as np, sys
from PIL import Image
N = 4096; S = 600.; r = np.random.default_rng(6); fx = np.fft.fftfreq(N)[:, None]; fy = np.fft.rfftfreq(N)[None]; K = np.sqrt(fx ** 2 + fy ** 2); K[0, 0] = 1
def ns(p, lo=0., hi=9.): w = np.fft.irfft2(np.fft.rfft2(r.normal(size=(N, N))) * K ** -p * (K > lo / N) * (K < hi), s=(N, N)); return ((w - w.mean()) / w.std()).astype('f4')
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
CITY = [(0, 62, 17), (-24, 38, 7), (30, 30, 8), (-58, 95, 12), (52, 108, 13), (-14, 128, 9), (96, 40, 14), (-110, 20, 10), (10, 175, 15), (-90, 190, 12)]      # x, y, radius in km: the first lies right in the way
if __name__ == '__main__':
    X, Y = np.meshgrid((np.arange(N) + .5) / N * S - 300, (np.arange(N) + .5) / N * S - 200, indexing='xy'); a, b, c = ns(1.6, 3), ns(1.1, 40), ns(1.9, 2); col = np.zeros((N, N, 3), 'f4')
    cell = 9; i, j = np.indices((N, N)); wob = (b * 1.2).astype(int); q = r.random((N // cell + 9, N // (cell * 2) + 9)); f = q[(i + wob) // cell + 2, (j + wob) // (cell * 2) + 2]; pal = np.array([(.115, .135, .05), (.17, .16, .075), (.075, .105, .035), (.21, .18, .10), (.09, .12, .045)], 'f4'); col[:] = pal[(f * 4.999).astype(int)]
    w = sm(.3, .7, a + .35 * b)[..., None]; col = col * (1 - w) + np.array([.032, .052, .022], 'f4') * w
    for lv, wd in ((0., .010), (.9, .006)): g = c + .10 * a; gy, gx = np.gradient(g); m = sm(1.5, .7, np.abs(g - lv) / (np.hypot(gx, gy) + 2e-4) / (wd * 300))[..., None]; col = col * (1 - m) + np.array([.030, .050, .060], 'f4') * m
    blk = r.random((N // 2 + 1, N // 2 + 1))[i // 2, j // 2]
    for x, y, R in CITY:
        d = np.hypot(X - x, Y - y) / R + .16 * a + .10 * b; u = sm(1.15, .55, d); u = u * (r.random((N, N)) < .35 + .75 * u); g = .20 + .20 * blk + .10 * sm(.5, .05, d); g = np.where(((i + wob) % 23 == 0) | ((j + wob) % 29 == 0), .12, g); col = col * (1 - u[..., None]) + (g[..., None] * np.array([1., .95, .88], 'f4')) * u[..., None]
    for n_ in range(16):      # motorways between cities
        p, t = CITY[r.integers(len(CITY))], CITY[r.integers(len(CITY))]; s = np.linspace(0, 1, 9000); px = p[0] + (t[0] - p[0]) * s + 5 * np.sin(s * 3.14) * np.sin(7 * s + n_); py = p[1] + (t[1] - p[1]) * s + 4 * np.sin(s * 3.14) * np.cos(5 * s + n_); u, v = ((py + 200) / S * N).astype(int), ((px + 300) / S * N).astype(int); k = (u > 0) & (u < N) & (v > 0) & (v < N); col[u[k], v[k]] = (.20, .19, .18)
    sea = sm(.0, .25, (X + 215 + 14 * c) / -20)[..., None]; col = col * (1 - sea) + np.array([.018, .045, .075], 'f4') * sea; col *= (1 + .10 * b)[..., None]
    srgb = np.where(col < .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055); Image.fromarray((np.clip(srgb, 0, 1) * 255).astype('u1')[::-1]).save('out/jj/map.png'); print('map done')
