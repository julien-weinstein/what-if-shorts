"""Italy at night from orbit, its boot cut off by a 1,049 km lightsaber (long-form #20).   python3 gpu/sbitaly.py OUT W H EX 't|ex,ey,ez:tx,ty,tz:FOV' ..   km; x east, y north of 41 N 14 E, z up; the Earth's centre at z = -6371
You stand on Sardinia; the blade tips over from upright. Held along the ground a straight blade sinks up to 21 km into the round Earth (chord). Rock and sea along it turn to gas that leaves at about 2 km/s."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..'); os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np, cv2, sbblade as SB, oxlook as O; from numba import njit, prange; from scipy import ndimage as ND
R = 6371.; P2 = np.array([-423., -185.]); D2 = np.array([581., 243.]); D2 /= np.linalg.norm(D2); L = 1048.576; T0, TS = .6, 2.0; HW = 900.; N = 2400
up = lambda x, y: np.array([x, y, math.sqrt(R * R - x * x - y * y) - R])
PIV = up(*P2) + [0, 0, .5]; END = up(*(P2 + D2 * L * .985)); VU = (PIV + [0, 0, R]) / np.linalg.norm(PIV + [0, 0, R]); AL = END - PIV; AL /= np.linalg.norm(AL)
def dir(t): a = min(1., max(0., (t - T0) / TS)) ** 1.35; th = math.acos(VU @ AL); s = math.sin(th); return (VU * math.sin(th * (1 - a)) + AL * math.sin(th * a)) / s
def noise(n, sc, seed, oc=5): r = np.random.default_rng(seed); o = np.zeros((n, n), 'f4'); a = 1.; [o.__iadd__(cv2.resize(r.normal(0, 1, (max(2, int(n / sc * 2 ** k)),) * 2).astype('f4'), (n, n), interpolation=cv2.INTER_CUBIC) * .55 ** k) for k in range(oc)]; return o / o.std()
def maps():
    f = 'out/sb/italy2.npz'
    if os.path.exists(f): z = np.load(f); return [z[k].astype('f4') for k in ('A', 'L', 'C', 'B')]
    z = np.load('out/sb/italy.npz'); h, L_ = z['h'].astype('f4'), z['L'].astype('f4'); land = h > .5; g = (np.arange(N) + .5) * 2 * HW / N - HW; X, Y = np.meshgrid(g, -g); gx, gy = ND.sobel(h, 1) / 8 / 750, -ND.sobel(h, 0) / 8 / 750; nn = np.sqrt(1 + (gx * 4) ** 2 + (gy * 4) ** 2); sh = np.clip((-gx * 4 * -.62 - gy * 4 * .45 + .62) / nn, 0, 1.6); A = np.where(land, (.05 + .05 * np.clip(h / 2500, 0, 1)) * sh, 0.); A = np.where(h > 2300, sh * .30 * np.clip((h - 2300) / 600, 0, 1) + A, A)
    c = noise(N, 420, 3, 7); c2 = noise(N, 60, 4, 6); C = np.clip((c + .35 * c2 - 1.05) * .55, 0, .85); m = np.exp(-((X - 120) ** 2 + (Y + 60) ** 2) / 420 ** 2); C *= 1 - .92 * m
    s = (X - P2[0]) * -D2[1] + (Y - P2[1]) * D2[0]; lo = (s < 0) & (X > -120) & (X < 395 - .25 * (Y + 200)) & (Y > -560); cell = np.random.default_rng(5).random((90, 90)); i = ((noise(N, 200, 8, 3) * 6 + X + HW) / 20).astype(int).clip(0, 89); j = ((noise(N, 200, 9, 3) * 6 + Y + HW) / 20).astype(int).clip(0, 89); B = np.where(lo, .25 + np.abs(s) / 330 * 2.2 + cell[i, j] * .9, 1e6); B = np.where((~lo) & (np.abs(s) < 16 + 10 * cell[i, j]) & (X > -40) & (X < 240), .1 + cell[i, j] * .5, B); np.savez_compressed(f, A=A.astype('f2'), L=L_.astype('f2'), C=C.astype('f2'), B=np.minimum(B, 6e4).astype('f2')); return [q.astype('f4') for q in (A, L_, C, B)]
@njit(fastmath=True)
def smp(a, x, y): n = a.shape[0]; u = min(max((x + 900.) / 1800. * n - .5, 0.), n - 1.01); v = min(max((900. - y) / 1800. * n - .5, 0.), n - 1.01); i = int(v); j = int(u); f = v - i; g = u - j; return (a[i, j] * (1 - g) + a[i, j + 1] * g) * (1 - f) + (a[i + 1, j] * (1 - g) + a[i + 1, j + 1] * g) * f
@njit(parallel=True, fastmath=True)
def draw(W, H, E, F, X, Y, q, A, Lm, C, B, NZ, sea, t, tb, S0, SD, SL, lit, tc, p2, d2, Len, adv, UP_, MO, O_, out, dep):
    Rk = 6371.
    for j in prange(H):
        for i in range(W):
            a = (i + .5 - W / 2) / (W / 2) * q; b = (H / 2 - j - .5) / (W / 2) * q; d = F + X * a + Y * b; l = math.sqrt((d * d).sum()); d = d / l; bb = (O_ * d).sum(); cc = (O_ * O_).sum() - Rk * Rk; D = bb * bb - cc; r = g = bl = 0.; dist = 1e9
            if D > 0 and -bb - math.sqrt(D) > 0:
                dist = -bb - math.sqrt(D); p = E + d * dist; x, y = p[0], p[1]; n = (p + UP_) / Rk; ins = min(1., max(0., (min(890. - abs(x), 890. - abs(y))) / 120.)); al = smp(A, x, y); ld = smp(Lm, x, y); cl = smp(C, x, y); bo = B[min(N_ - 1, max(0, int((900. - y) / .75))), min(N_ - 1, max(0, int((x + 900.) / .75)))]
                mu = max(.05, -(d * n).sum()); k = 1.
                if t > tb + bo: k = 0.
                elif t > tb + bo - .35: k = .25 + .75 * (math.sin(t * 9. + bo * 50.) > 0)
                e = ld * ins * k * (1 - .8 * cl); e = min(e, 9.) * .8; r += e * 1.0; g += e * .66; bl += e * .34; m = al * .30; hv = MO - d; hv /= math.sqrt((hv * hv).sum()); sp = max(0., (hv * n).sum()) ** 900 * .055 * (1 - cl); se = (1. if al == 0 else 0.); r += m * .55 + se * (.0016 + sp); g += m * .68 + se * (.0036 + sp); bl += m * 1.0 + se * (.0085 + sp * 1.1); c_ = cl * .050; gl = e * 0.; r += c_ * .6; g += c_ * .72; bl += c_
                if lit > 0:      # light of the blade
                    w = p - S0; s = min(max((w * SD).sum(), 0.), SL); v = w - SD * s; h2 = (v * v).sum(); u = lit * 5.5 / (math.sqrt(h2) + 9.) * (.25 + .75 * max(0., -(v * n).sum() / math.sqrt(h2 + 1e-6))); f = (al * 2.2 + se * .05 + cl * .7 + .02) * u; r += f * .12; g += f; bl += f * .25
                s = (x - p2[0]) * d2[0] + (y - p2[1]) * d2[1]; v = (x - p2[0]) * -d2[1] + (y - p2[1]) * d2[0]; ag = t - tc
                if ag > 0 and 0 < s < Len:
                    wv = 2.2 * smp(NZ, s * 1.7 - 850., 300.) ; z = abs(v + wv * .8); wd = (1.1 + .9 * min(ag, 6.)) * (.7 + .5 * smp(NZ, s * 3 % 1700 - 850., -200.)); wd = max(.5, wd); gl = math.exp(-(z / wd) ** 2) * 7. + math.exp(-z / (11. + 3 * min(ag, 8.))) * .42; gl *= min(1., ag * 4.) * (1. if se == 0 else .45) * (.75 + .25 * smp(NZ, s * 2 % 1700 - 850., 500.)); r += gl * 1.; g += gl * .36; bl += gl * .07
                hz = min(1.2, .035 / mu); r += hz * .035; g += hz * .060; bl += hz * .120
            tm = -bb; rm = math.sqrt(max(0., (O_ * O_).sum() - bb * bb)) - Rk
            if tm > 0 and D <= 0 or (D > 0 and tm > 0 and rm > -60): hh = rm if D <= 0 else 0.; ag1 = math.exp(-((hh - 92.) / 7.) ** 2) * .026 if D <= 0 else 0.; sc = math.exp(-max(0., hh) / 9.) * (.075 if D <= 0 else .05 * math.exp(rm / 25.)); r += ag1 * .42 + sc * .25; g += ag1 * .85 + sc * .5; bl += ag1 * .25 + sc * 1.0
            ag = t - tc
            if ag > 0:      # the curtain of vapour over the cut
                dx = d[0] * -d2[1] + d[1] * d2[0]; ex = (E[0] - p2[0]) * -d2[1] + (E[1] - p2[1]) * d2[0]; wd = 6. + 5.5 * ag ** .8; top = 2.6 * ag / (1 + ag * .05) + 2.
                if abs(dx) > 1e-4:
                    t0 = (-wd * 1.6 - ex) / dx; t1 = (wd * 1.6 - ex) / dx; t0, t1 = min(t0, t1), min(max(t0, t1), dist); t0 = max(t0, 0.)
                    if t1 > t0:
                        st = (t1 - t0) / 26.; T = 1.; ph = ((i * 73 + j * 151) % 97) / 97.
                        for k_ in range(26):
                            tt = t0 + (k_ + ph) * st; p = E + d * tt; s = (p[0] - p2[0]) * d2[0] + (p[1] - p2[1]) * d2[1]
                            if s < 0 or s > Len: continue
                            hh = math.sqrt(p[0] ** 2 + p[1] ** 2 + (p[2] + Rk) ** 2) - Rk; v = ex + dx * tt; n1 = smp(NZ, (s * 5. + hh * 2. - adv * 26) % 1700 - 850., (v * 7. + hh * 9. - adv * 60) % 1700 - 850.); n2 = smp(NZ, (s * 17. - hh * 6.) % 1700 - 850., (v * 20. + hh * 24. - adv * 130) % 1700 - 850.); tl = top * (1.0 + .32 * smp(NZ, s * 4. % 1700 - 850., 10.) + .12 * n1); 
                            if hh > tl or hh < -1: continue
                            we = wd * (.35 + .65 * hh / top) * (1 + .25 * n1); de = math.exp(-(v / we) ** 2) * min(1., (tl - hh) / (.25 * top + .5)) * max(0., 1 + .8 * n1 + .5 * n2) * .11; a_ = 1 - math.exp(-de * st); w = T * a_; T *= 1 - a_; gl = 1.5 * math.exp(-hh / (2.5 + .35 * top)) * (.6 + .4 * max(0., 1 - abs(v) / we)); r += w * (.030 + gl * 1.0); g += w * (.036 + gl * .38); bl += w * (.050 + gl * .09)
                        # what lies behind is hidden
                        r0 = 1 - T; r = r if r0 == 0 else r - 0.; 
            out[j, i, 0] = r; out[j, i, 1] = g; out[j, i, 2] = bl; dep[j, i] = dist / l if dist < 1e8 else 1e9
N_ = 2400; MP = None
def render(t, c, W, H, on=1., dt=1 / 30, ss=1.5):
    global MP
    if MP is None: a = maps(); MP = (*a, noise(1024, 90, 31, 5))
    e, g, f = c; E = np.array(e, float); F, X, Y = SB.basis(E, g); w, h = int(W * ss) // 2 * 2, int(H * ss) // 2 * 2; out = np.zeros((h, w, 3)); dep = np.zeros((h, w)); d = dir(t); tc = T0 + TS * .985; draw(w, h, E, F, X, Y, math.tan(math.radians(f) / 2), *MP, 0., t, tc, PIV, d, L, on * (1. if t > -1 else 0), tc, P2, D2, L, t, np.array([0., 0., R]), np.array([-.30, .62, .72]), E + [0, 0, R], out, dep); I = cv2.resize(out.astype('f4'), (W, H), interpolation=cv2.INTER_AREA); z = cv2.resize(dep.astype('f4'), (W, H), interpolation=cv2.INTER_NEAREST)
    r = np.random.default_rng(3); s = r.normal(0, 1, (2600, 3)); s /= np.linalg.norm(s, axis=1, keepdims=True); m = .05 * r.pareto(1.5, 2600).clip(0, 10) + .03; v = s @ F; k = v > .05; q = math.tan(math.radians(f) / 2); px = (W / 2 + s[k] @ X / v[k] / q * W / 2).astype(int); py = (H / 2 - s[k] @ Y / v[k] / q * W / 2).astype(int); ok = (px >= 0) & (py >= 0) & (px < W) & (py < H); ok[ok] &= z[py[ok], px[ok]] > 1e8; np.add.at(I, (py[ok], px[ok]), m[k][ok][:, None] * np.float32([.9, .95, 1.]))
    on = on * max(0., 1 - max(0., t - tc - .15) / .35)
    if on <= 0: return I
    n = 1 if t + dt < T0 or t - dt > T0 + TS else 16; zz = np.where(z > 1e8, 1e9, z + 60.); return SB.blade(I, zz, E, np.array(g, float), f, [(PIV, dir(t + dt * .5 * s), L, .05) for s in (np.linspace(-.5, .5, n) if n > 1 else (0.,))], rmin=2.0, gain=on)
if __name__ == '__main__':
    out, W, H, ex = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    for j, a in enumerate(sys.argv[5:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); I = render(float(t), (eval(e), eval(g), float(v)), W, H); x = O.film(O.bloom(I * ex)); cv2.imwrite(f'{out}{j}.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94]); print('SAVED', j, round(time.time() - t0, 1), flush=True)
