"""Landscapes of long-form #20 from real relief (sbmaps.py): Alps levelled, a second Grand Canyon, Florida sawn off.   python3 gpu/sbland.py NAME OUT W EX 't|ex,ey,ez:tx,ty,tz:FOV' ..   km; x east, y north of the middle of the map, z up; the ground falls away as on the round Earth
alps     a 131 km blade sweeps one level plane; what stood above it is loose rock on a molten face and runs into the valleys: depth-averaged flow of rubble (Savage-Hutter) on the real relief
canyon   a 16 km blade comes down once: rock along it turns to gas and throws the walls apart; trench .5 km wide, as deep as the real canyon
florida  a 262 km blade comes down along the state line; then the sea runs in from both ends"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..'); os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np, cv2, sbblade as SB, oxlook as O, sbmaps as MP; from numba import njit, prange; from scipy import ndimage as ND
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def noise(n, sc, seed, oc=6, g=.55): r = np.random.default_rng(seed); o = np.zeros((n, n), 'f4'); [o.__iadd__(cv2.resize(r.normal(0, 1, (max(2, int(n / sc * 2 ** k)),) * 2).astype('f4'), (n, n), interpolation=cv2.INTER_CUBIC) * g ** k) for k in range(oc) if n / sc * 2 ** k < 2 * n]; return o / o.std()
NZ = noise(1024, 90, 31, 5); NZ = np.ascontiguousarray(NZ * 1.)
def mixc(stops, v): s = np.array([q[0] for q in stops], float); c = np.array([q[1] for q in stops], float); return np.stack([np.interp(v, s, c[:, k]) for k in range(3)], -1).astype('f4')
lerp = lambda a, b, k: a + (b - a) * k[..., None]; ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
@njit(fastmath=True)
def fold(x, hf): x = (x + hf) % (4 * hf); return (x if x < 2 * hf else 4 * hf - x) - hf      # beyond the map the land goes on, mirrored
@njit(fastmath=True)
def smp(a, x, y, hf): x = fold(x, hf); y = fold(y, hf); n = a.shape[0]; u = min(max((x + hf) / (2 * hf) * n - .5, 0.), n - 1.01); v = min(max((hf - y) / (2 * hf) * n - .5, 0.), n - 1.01); i = int(u); j = int(v); f = u - i; g = v - j; return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
@njit(fastmath=True)
def nz(a, u, v): u = u % 1022.; v = v % 1022.; i = int(u); j = int(v); f = u - i; g = v - j; return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
@njit(parallel=True, fastmath=True)
def draw(W, H, E, F, X, Y, q, h, al, wat, heat, hf, top, sun, fog, amb, cl, cz, N_, S0, SD, SL, lit, rl, cu, p2, d2, hm, out, dep):      # cu = length, half width, height, heat, thickness, size of the lumps, phase; lit, rl = light of the blade and its reach
    cell = 2 * hf / h.shape[0]; Rk = 6371.
    for j in prange(H):
        for i in range(W):
            a = (i + .5 - W / 2) / (W / 2) * q; b = (H / 2 - j - .5) / (W / 2) * q; d = F + X * a + Y * b; l = math.sqrt((d * d).sum()); d = d / l; r = g = bl = 0.; dist = 1e9; t = 0.; hit = False; ht2 = d[0] ** 2 + d[1] ** 2
            # entry into the layer where there is ground (curved)
            A = ht2 / (2 * Rk); B = d[2] + (E[0] * d[0] + E[1] * d[1]) / Rk; C = E[2] + (E[0] ** 2 + E[1] ** 2) / (2 * Rk) - top; D = B * B - 4 * A * C
            go = True
            if C > 0:
                if D <= 0 or B >= 0: go = False
                else: t = (-B - math.sqrt(D)) / (2 * A) if A > 1e-12 else -C / B
            if go:
                px = q / (W / 2); last = t
                for k in range(900):
                    x = E[0] + d[0] * t; y = E[1] + d[1] * t; z = E[2] + d[2] * t + (x * x + y * y) / (2 * Rk)
                    if z > top + .01 or t > 40 * hf: break
                    f = z - smp(h, x, y, hf)
                    if f < 0:
                        lo = last; hi = t
                        for _ in range(7):
                            m = (lo + hi) / 2; x = E[0] + d[0] * m; y = E[1] + d[1] * m; z = E[2] + d[2] * m + (x * x + y * y) / (2 * Rk)
                            if z < smp(h, x, y, hf): hi = m
                            else: lo = m
                        t = hi; hit = True; break
                    last = t; t += max(.35 * f, .55 * cell, .5 * px * t)
            S = 0.
            if hit:
                dist = t; x = E[0] + d[0] * t; y = E[1] + d[1] * t; zc = smp(h, x, y, hf); e = max(cell, .7 * t * q / (W / 2)); nx = -(smp(h, x + e, y, hf) - smp(h, x - e, y, hf)) / (2 * e); ny = -(smp(h, x, y + e, hf) - smp(h, x, y - e, hf)) / (2 * e); nl = math.sqrt(nx * nx + ny * ny + 1); nx /= nl; ny /= nl; nn = 1 / nl
                fx = fold(x, hf); fy = fold(y, hf); u = min(max(int((fx + hf) / (2 * hf) * al.shape[0]), 0), al.shape[0] - 1); v = min(max(int((hf - fy) / (2 * hf) * al.shape[0]), 0), al.shape[0] - 1); w = wat[v, u]
                if t * q / (W / 2) < 1.5 * cell: c0 = smp(al[..., 0], x, y, hf); c1 = smp(al[..., 1], x, y, hf); c2 = smp(al[..., 2], x, y, hf)
                else: c0 = al[v, u, 0]; c1 = al[v, u, 1]; c2 = al[v, u, 2]
                mu = max(0., nx * sun[0] + ny * sun[1] + nn * sun[2])
                if w > .5: mu = sun[2]
                S = 1.; s = 1.5 * cell
                if mu > 0:
                    for k in range(70):
                        zz = zc + .1 * cell + s * sun[2]
                        if zz > top: break
                        g_ = zz - smp(h, x + sun[0] * s, y + sun[1] * s, hf)
                        if g_ < 0: S = 0.; break
                        S = min(S, .4 + 24 * g_ / s); s += max(1.2 * cell, .5 * g_)
                cs = 0.
                if cz > 0: cs = smp(cl, x + sun[0] / sun[2] * cz, y + sun[1] / sun[2] * cz, hf)
                L = 2.5 * mu * min(S, 1.) * (1 - .75 * cs); sk = amb * (.6 + .4 * nn); hz = smp(hm, x, y, hf); sk *= min(1.15, max(.45, 1 + hz))
                r = c0 * (L + sk * .80); g = c1 * (L * .93 + sk * .95); bl = c2 * (L * .82 + sk * 1.2)
                if w > .5: hx = sun[0] - d[0]; hy = sun[1] - d[1]; hv = sun[2] - d[2]; sp = (hv / math.sqrt(hx * hx + hy * hy + hv * hv)) ** 260 * 1.2 * (1 - cs) * (1 + .3 * nz(N_, x / cell * .7, y / cell * .7)); fr = .02 + .5 * (1 - min(1., abs(d[2]))) ** 5; r += sp + fr * .35; g += sp + fr * .50; bl += sp + fr * .75
                he = smp(heat, x, y, hf) if abs(x) < hf and abs(y) < hf else 0.
                if he > 0: n1 = nz(N_, x / cell * .30, y / cell * .30); n2 = nz(N_, x / cell * 1.3, y / cell * 1.3); he *= max(.08, 1 + .5 * n1 + .35 * n2); r += he; g += he * (.16 + .24 * min(1., he / 3)); bl += he * (.02 + .07 * min(1., he / 3))
                if lit > 0:
                    w0 = x - S0[0]; w1 = y - S0[1]; w2 = zc - (x * x + y * y) / (2 * Rk) - S0[2]; s = min(max(w0 * SD[0] + w1 * SD[1] + w2 * SD[2], 0.), SL); w0 -= SD[0] * s; w1 -= SD[1] * s; w2 -= SD[2] * s; h2 = math.sqrt(w0 * w0 + w1 * w1 + w2 * w2) + .02 * rl; u_ = lit * rl / h2 * math.exp(-h2 / rl) * max(.15, -(w0 * nx + w1 * ny + w2 * nn) / h2); r += c0 * u_ * .12; g += (c1 + .02) * u_; bl += c2 * u_ * .25
            f = (1 - math.exp(-t / fog * math.exp(-max(0., (E[2] + d[2] * t * .5)) / 9.))) if hit else 1.
            if not hit:      # sky
                u_ = max(0., d[2]); hh = 1.
                if E[2] > 30: bb = E[2] * 2 * Rk; dip = math.sqrt(bb) / Rk; ang = d[2] + dip; hh = math.exp(-max(0., ang) / .018); r, g, bl = .30 * hh, .52 * hh, .95 * hh
                else: hh = math.exp(-u_ * 5.); r, g, bl = .10 + .45 * hh, .24 + .44 * hh, .62 + .30 * hh
            else: r = r * (1 - f) + f * .50; g = g * (1 - f) + f * .62; bl = bl * (1 - f) + f * .82
            if cz > 0 and d[2] < 0:      # clouds seen from above
                t1 = (cz - E[2]) / d[2]
                if 0 < t1 < dist:
                    x = E[0] + d[0] * t1; y = E[1] + d[1] * t1; a_ = smp(cl, x, y, hf)
                    if a_ > .004: sh = smp(cl, x + sun[0] * 2.2, y + sun[1] * 2.2, hf); m = max(.55, 1.15 - .6 * max(0., sh - a_ * .8)) * 1.5; r = r * (1 - a_) + a_ * m; g = g * (1 - a_) + a_ * m; bl = bl * (1 - a_) + a_ * m * 1.02
            if cu[0] > 0:      # the curtain of vapour over the cut
                dx = -d[0] * d2[1] + d[1] * d2[0]; ex = -(E[0] - p2[0]) * d2[1] + (E[1] - p2[1]) * d2[0]; wd = cu[1]; tp = cu[2]; sc = cu[5]
                if abs(dx) < 1e-5: dx = 1e-5
                t0 = (-wd * 2 - ex) / dx; t1 = (wd * 2 - ex) / dx; t0, t1 = max(0., min(t0, t1)), min(max(t0, t1), dist)
                if t1 > t0:
                    n_ = 48; st = (t1 - t0) / n_; T = 1.; ph = ((i * 73 + j * 151) % 97) / 97.; rr = gg = b_ = 0.
                    for k in range(n_):
                        tt = t0 + (k + ph) * st; x = E[0] + d[0] * tt; y = E[1] + d[1] * tt; s = (x - p2[0]) * d2[0] + (y - p2[1]) * d2[1]
                        if s < 0 or s > cu[0]: continue
                        z = E[2] + d[2] * tt + (x * x + y * y) / (2 * Rk) - cu[7]; v = ex + dx * tt; n1 = nz(N_, s / sc * 30 + 7 * z / sc, v / sc * 30 - cu[6] * 18 + z / sc * 24); n2 = nz(N_, s / sc * 105 + 31 * z / sc, v / sc * 105 + z / sc * 80 - cu[6] * 46) * .75 + .6 * nz(N_, s / sc * 330 - 90 * z / sc, v / sc * 300 + z / sc * 260 - cu[6] * 90); tl = tp * (1 + .34 * nz(N_, s / sc * 22, 40.) + .14 * n1); en = min(1., min(s, cu[0] - s) / (1.2 * wd)); tl *= en
                        if z > tl or z < -1.9: continue
                        zu = max(0., z / tp); we = wd * (.42 + .58 * zu) * (1 + .25 * n1); de = math.exp(-(v / we) ** 2) * min(1., (tl - z) / (.3 * tp)) * max(0., .75 + .9 * n1 + .8 * n2) * 1.3 * cu[4] / wd; a_ = 1 - math.exp(-de * st); w = T * a_; T *= 1 - a_; gl = cu[3] * math.exp(-3.2 * zu) * (.5 + .5 * max(0., 1 - abs(v) / we)) * max(.1, 1 - .6 * n2); m = max(.10, .72 + .34 * n1 + .34 * n2 + .35 * v / we * (-sun[0] * d2[1] + sun[1] * d2[0])); rr += w * (m * cu[8] + gl); gg += w * (m * cu[9] + gl * .36); b_ += w * (m * cu[10] + gl * .07)
                    r = r * T + rr; g = g * T + gg; bl = bl * T + b_
            out[j, i, 0] = r; out[j, i, 1] = g; out[j, i, 2] = bl; dep[j, i] = dist / l if dist < 1e8 else 1e9
class Land:
    fog, amb, cz, rl, ss = 260., .55, 0., 3., 1.25; CU = np.zeros(11); cl = np.zeros((2, 2), 'f4')
    def start(S, name): S.name = name; S.h0 = MP.get(name) / 1000.; S.LA, S.LO, S.hf, S.N, _ = MP.M[name]; S.cell = 2 * S.hf / S.N; g = (np.arange(S.N) + .5) * S.cell - S.hf; S.gx, S.gy = g.astype('f4'), -g.astype('f4'); S.heat = np.zeros((S.N, S.N), 'f4'); S.slope = np.hypot(np.gradient(S.h0, axis=1), np.gradient(S.h0, axis=0)) / S.cell
    def hollow(S, h, k): return np.clip((h - cv2.GaussianBlur(h, (0, 0), k)) / (k * S.cell) * 1.6, -.6, .3).astype('f4')
    def along(S): u = S.gx[None] - S.P[0]; v = S.gy[:, None] - S.P[1]; return u * S.D[0] + v * S.D[1], -u * S.D[1] + v * S.D[0]
    def light(S, t): return 0.
    def render(S, t, c, W, H, on=1., dt=1 / 30):
        h, al, heat, cu = S.state(t); e, g, f = c; E = np.array(e, float); F, X, Y = SB.basis(E, g); w, hh = int(W * S.ss) // 2 * 2, int(H * S.ss) // 2 * 2; out = np.zeros((hh, w, 3)); dep = np.zeros((hh, w)); d = S.dir(t); draw(w, hh, E, F, X, Y, math.tan(math.radians(f) / 2), h, al, S.wat, heat, S.hf, float(h.max()) + .01, S.sun, S.fog, S.amb, S.cl, S.cz, NZ, S.PIV, d, S.L, 1.2 * on * S.lit(t), S.rl, np.asarray(cu, float), np.asarray(S.P, float), np.asarray(S.D, float), S.hm, out, dep); I = cv2.resize(out.astype('f4'), (W, H), interpolation=cv2.INTER_AREA); z = cv2.resize(dep.astype('f4'), (W, H), interpolation=cv2.INTER_NEAREST); on = on * S.lit(t)
        if on <= 0: return I
        n = 1 if t + dt < S.T0 or t - dt > S.T0 + S.TS else 16; return SB.blade(I, np.where(z > 1e8, 1e9, z * 1.002 + S.cell), E, np.array(g, float), f, [(S.PIV, S.dir(t + dt * .5 * s), S.L, S.th) for s in (np.linspace(-.5, .5, n) if n > 1 else (0.,))], rmin=2., gain=on)
    def lit(S, t): return float(np.clip(1 - (t - S.T0 - S.TS - .25) / .3, 0, 1))
def chop(S, t):      # blade comes down in the vertical plane of the cut
    a = min(1., max(0., (t - S.T0) / S.TS)) ** 1.5; th = S.A0 + (S.A1 - S.A0) * a; return np.array([S.D[0] * math.cos(th), S.D[1] * math.cos(th), math.sin(th)])
class Florida(Land):
    def __init__(S):
        S.start('florida'); f = lambda la, lo: np.array([float(q) for q in MP.fwd(la, lo, S.LA, S.LO)]); S.P = f(30.02, -84.02); q = f(30.42, -81.38); S.D = unit(q - S.P); S.L = 262.144; S.T0, S.TS, S.A0, S.A1, S.th = .7, 1.2, math.radians(78), -.0205, .05; S.PIV = np.array([*S.P, .2 - S.P @ S.P / 12742]); S.cz, S.fog, S.amb, S.rl = 7., 2600., .50, 16.; S.sun = unit((.42, -.46, .78)); h = S.h0
        land = h > .0006; lab, n = ND.label(land); sz = np.bincount(lab.ravel()); land &= sz[lab] > 12; S.land = land; n1, n2 = noise(S.N, 240, 3), noise(S.N, 24, 4); v = .5 + .22 * n1 + .16 * n2; flat = ss(.012, .003, h); a = mixc([(0, (.030, .060, .022)), (.5, (.060, .095, .035)), (1, (.15, .16, .075))], v); a = lerp(a, mixc([(0, (.045, .065, .038)), (1, (.10, .11, .07))], v), flat * .7); r = np.random.default_rng(3)
        for la, lo, p in ((25.9, -80.22, 1.), (26.35, -80.15, .8), (26.75, -80.12, .6), (27.95, -82.45, 1.), (28.54, -81.38, .9), (30.33, -81.66, .7), (26.6, -81.85, .5), (27.3, -82.5, .4), (30.44, -84.28, .35), (29.65, -82.33, .3), (28.1, -80.65, .4), (29.2, -81.05, .35), (33.75, -84.39, .9)): x, y = f(la, lo); k = np.exp(-(((S.gx[None] - x) ** 2 + (S.gy[:, None] - y) ** 2) / (2 * (17 * p) ** 2))) * ss(-.3, 1.2, n2 + .4); a = lerp(a, np.float32([.30, .29, .27]), np.clip(k * .85, 0, .8))
        beach = ND.binary_dilation(~land, iterations=2) & land; a[beach] = a[beach] * .35 + np.float32([.60, .55, .42]) * .65; dp = np.clip(-h * 1000, 0, 4000); sea = mixc([(0, (.16, .36, .33)), (4, (.075, .25, .25)), (14, (.030, .15, .19)), (45, (.014, .075, .135)), (200, (.008, .034, .085)), (2500, (.005, .020, .058))], dp * (1 + .25 * n2)); S.al = np.where(land[..., None], a, sea).astype('f4'); S.wat = (~land).astype('f4'); S.h = np.where(land, np.maximum(h, 0) * 2.0, 0).astype('f4'); S.hm = S.hollow(S.h * 3, 6)
        c1, c2, c3 = noise(S.N, 700, 11, 7, .6), noise(S.N, 40, 12, 5, .62), noise(S.N, 1400, 13, 3); popc = ss(.55, 1.7, c2 + .5 * c1) * ss(-.4, 1.1, c3 + land * .5) * .85; veil = ss(.9, 2.6, c1 + .35 * c2 + .3 * c3) * .9; S.cl = np.clip(np.maximum(popc, veil), 0, .95).astype('f4'); S.s, S.v = S.along(); S.n1 = n1; S.n2 = n2; del c1, c2, c3; S.cl *= np.clip((np.abs(S.v) - 8) / 30, 0, 1)      # clear sky over the cut
        S.coast = (S.s > 0) & (S.s < 250) & (np.abs(S.v) < 40); on = S.land & (np.abs(S.v) < .5) & (S.s > 0) & (S.s < 262); S.s0, S.s1 = S.s[on].min(), S.s[on].max(); print('across', S.s0, S.s1)
    dir = chop
    def state(S, t):
        g = t - S.T0 - S.TS * .96
        if g <= 0: return S.h, S.al, S.heat, S.CU
        w = 2.4 + 2.4 * min(1, g / 2) + .55 * S.n2[..., :] * 1.; k = (np.abs(S.v) < 40) & (S.s > 0) & (S.s < S.L); al = S.al.copy(); he = np.zeros_like(S.heat); v = np.abs(S.v[k] + .8 * S.n1[k]); wk = w[k]; cut = ss(1.0, .75, v / wk) * S.land[k]; fl = S.flood(t); ds = np.minimum(S.s[k] - S.s0, S.s1 - S.s[k]); wet = ss(fl + 2, fl - 2, ds) if fl > 0 else 0 * ds; a = al[k]; a *= (1 - .55 * np.exp(-v / 14) * S.land[k])[:, None]; a = a * (1 - cut[:, None]) + cut[:, None] * (np.float32([.03, .02, .016]) * (1 - wet[:, None]) + wet[:, None] * np.float32([.022, .13, .17])); front = np.exp(-((ds - fl) / 2.5) ** 2) * .7 * (fl > 0) * ss(2.2, 1., v / wk); a = a * (1 - front[:, None]) + front[:, None] * .85; al[k] = a; hot = (cut * 5.5 + .9 * np.exp(-v / 3.2) * S.land[k]) * (1 - wet) * (1 if fl <= 0 else .8); he[k] = hot * min(1, g * 5); S.last = fl
        cu = [S.L * .985, 4.5 + 10 * (1 - math.exp(-g / 2.2)), 4 + 38 * (1 - math.exp(-g / 2.5)), 1.5 * math.exp(-g / 7), .9 * math.exp(-max(0, g - 2.5) / 2.2), 24., g, 0., .95, .95, .97]; return S.h, al, he, cu
    def flood(S, t): return max(0., t - 5.) * 24.      # km from each coast, sped up
class Canyon(Land):
    def __init__(S):
        S.start('canyon'); S.P = np.array([-3.6, -9.2]); S.D = unit((.20, .98)); S.L = 16.384; S.T0, S.TS, S.A0, S.A1, S.th = .9, .9, math.radians(80), -.105, .012; S.fog, S.amb, S.rl, S.ss = 95., .50, 1.3, 1.25; S.sun = unit((-.72, .10, .50)); h = S.h0; z0 = float(MP.smp(h, 0, 0)) if 0 else None; i = int((S.hf - S.P[1]) / S.cell); j = int((S.P[0] + S.hf) / S.cell); S.PIV = np.array([*S.P, h[i, j] + .25]); S.n1, S.n2, n3 = noise(S.N, 300, 3), noise(S.N, 26, 4), noise(S.N, 8, 5, 3)
        z = h * 1000 + 14 * S.n1 + 5 * S.n2; rock = mixc([(700, (.085, .060, .052)), (940, (.115, .080, .065)), (985, (.21, .145, .10)), (1060, (.26, .22, .14)), (1200, (.22, .20, .13)), (1260, (.30, .25, .17)), (1290, (.40, .165, .085)), (1440, (.44, .185, .095)), (1460, (.34, .13, .075)), (1560, (.42, .17, .09)), (1590, (.36, .125, .07)), (1720, (.44, .18, .10)), (1760, (.38, .11, .055)), (1850, (.42, .13, .065)), (1865, (.62, .50, .34)), (1960, (.60, .49, .34)), (1975, (.44, .32, .20)), (2050, (.50, .41, .29)), (2150, (.54, .47, .35)), (2800, (.50, .44, .33))], z); band = 1 + .16 * np.sin(z / 9.) + .10 * np.sin(z / 3.7 + S.n1); rock *= band[..., None]; top = ss(1900, 2050, z) * ss(.55, .25, S.slope); wood = mixc([(0, (.030, .045, .020)), (.45, (.060, .070, .034)), (1, (.24, .20, .12))], .45 + .2 * S.n2 + .16 * n3 - .1 * ss(2250, 2500, z)); tal = ss(.75, .35, S.slope) * (1 - top); rock = lerp(rock, rock * .6 + np.float32([.10, .085, .05]), tal * .55); a = lerp(rock, wood, top); river = (h * 1000 < 770) & (S.slope < .10) & (z > 0); lo = h - ND.minimum_filter(h, 41); river = (lo * 1000 < 4) & (S.slope < .12) & (h < .80); a[river] = (.055, .085, .060); S.wat = river.astype('f4'); S.al0 = a.astype('f4'); S.hm = S.hollow(h, 14); S.s, S.v = S.along(); S.n3 = n3
    dir = chop
    def state(S, t):
        g = t - S.T0 - S.TS
        if g <= -.02: return S.h0, S.al0, S.heat, S.CU
        g = max(g, .01); w = .27 * (1 - math.exp(-g / .9)) + .02; k = (np.abs(S.v) < 2.6) & (S.s > -1) & (S.s < S.L + 1); end = ss(0, .25, S.s[k]) * ss(S.L, S.L - .25, S.s[k]); v = np.abs(S.v[k] + .020 * S.n1[k] + .008 * S.n2[k]); h = S.h0.copy(); al = S.al0.copy(); he = np.zeros_like(h); h0 = h[k]; fl = np.float32(.66 + .012 * S.n2[k]); wk = w * (1 + .10 * S.n2[k]); wall = np.clip((v - wk * .42) / (wk * .58 + .30 * np.clip(h0 - .66, 0, 2) * min(1, g / 1.5) ** .5), 0, 1); u = wall + .05 * np.sin(wall * 25) * (1 - wall); hc = fl + np.maximum(0, h0 - fl) * u; rim = .060 * np.exp(-np.maximum(0, v - wk - .3) / .16) * (wall >= 1) * min(1, g / 2); hh = np.where(h0 > fl, hc, h0) * 1. + rim; h[k] = h0 + (hh - h0) * end; cut = (wall < 1) * end
        a = al[k]; fresh = np.float32([.20, .095, .06]) * (1 + .25 * np.sin(h[k] * 1000 / 7.))[:, None]; a = a * (1 - cut[:, None] * .8) + fresh * cut[:, None] * .8; dust = np.exp(-np.maximum(0, v - .3) / .55) * end * min(1, g / 3) * np.clip(.8 + .2 * S.n2[k], 0, 1); a = a * (1 - .75 * dust[:, None]) + .75 * dust[:, None] * np.float32([.34, .22, .15]); al[k] = a; he[k] = end * (5.5 * ss(.30, .0, wall) + 1.9 * (1 - wall) ** 1.6 * (wall < 1)) * (.35 + .65 * math.exp(-g / 14))
        cu = [S.L, .25 + 1.05 * (1 - math.exp(-g / 1.6)), .2 + 3.4 * (1 - math.exp(-g / 1.8)), 2.6 * math.exp(-g / 2.2), 2.6 * math.exp(-max(0, g - 1.2) / 1.5), 2.6, g, 1.5, .62, .44, .33]; return h, al, he, cu
# ---- the Alps: what is cut off flows
@njit(parallel=True, fastmath=True)
def flow(b, H, hu, hv, X0, Y0, mu, dx, dt, Hn, un, vn, Xn, Yn):      # one step; b = ground, H = loose rock (m), hu, hv = momentum; X0, Y0 = where the rock came from
    n, m = b.shape; g = 9.81
    for j in prange(1, n - 1):
        for i in range(1, m - 1):
            fh = fu = fv = 0.
            for s, di, dj in ((1, 1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, -1)):
                J, I = j + dj, i + di; z = max(b[j, i], b[J, I]); hl = max(0., b[j, i] + H[j, i] - z); hr = max(0., b[J, I] + H[J, I] - z); ul = hu[j, i] / H[j, i] if H[j, i] > .5 else 0.; vl = hv[j, i] / H[j, i] if H[j, i] > .5 else 0.; ur = hu[J, I] / H[J, I] if H[J, I] > .5 else 0.; vr = hv[J, I] / H[J, I] if H[J, I] > .5 else 0.
                wl = (ul if dj == 0 else vl) * s; wr = (ur if dj == 0 else vr) * s; c = max(abs(wl) + math.sqrt(g * hl), abs(wr) + math.sqrt(g * hr)); f = .5 * (hl * wl + hr * wr) - .5 * c * (hr - hl); fh += f; p = .5 * g * (hl * hl + hr * hr) * .5 + .5 * g * (H[j, i] ** 2 - hl * hl); mu_ = .5 * (hl * wl * ul + hr * wr * ur) - .5 * c * (hr * ur - hl * ul); mv_ = .5 * (hl * wl * vl + hr * wr * vr) - .5 * c * (hr * vr - hl * vl)
                p = .5 * (.5 * g * hl * hl + .5 * g * hr * hr) + .5 * g * (H[j, i] ** 2 - hl * hl)
                if dj == 0: mu_ += p * s
                else: mv_ += p * s
                fu += mu_; fv += mv_
            h = max(0., H[j, i] - dt / dx * fh); qu = hu[j, i] - dt / dx * fu; qv = hv[j, i] - dt / dx * fv; sp = math.sqrt(qu * qu + qv * qv)
            if h > .5:
                dec = mu[j, i] * g * h * dt; k = max(0., 1 - dec / sp) if sp > 0 else 0.; vmax = 220. * h
                if sp * k > vmax: k = vmax / sp
                qu *= k; qv *= k
            else: qu = qv = 0.
            Hn[j, i] = h; un[j, i] = qu; vn[j, i] = qv
            u = qu / h if h > 5 else 0.; v = qv / h if h > 5 else 0.; x = min(max(i - u * dt / dx, 0.), m - 1.01); y = min(max(j - v * dt / dx, 0.), n - 1.01); I = int(x); J = int(y); f = x - I; g_ = y - J; Xn[j, i] = (X0[J, I] * (1 - f) + X0[J, I + 1] * f) * (1 - g_) + (X0[J + 1, I] * (1 - f) + X0[J + 1, I + 1] * f) * g_; Yn[j, i] = (Y0[J, I] * (1 - f) + Y0[J, I + 1] * f) * (1 - g_) + (Y0[J + 1, I] * (1 - f) + Y0[J + 1, I + 1] * f) * g_
class Alps(Land):
    Q = 3
    def __init__(S):
        S.start('alps'); S.P = np.array(MP.fwd(46.94, 7.44, S.LA, S.LO), float); S.L, S.T0, S.TS, S.th = 131.072, .7, 2.2, .03; S.aim = math.atan2(-60, 40.); S.arc = math.radians(150); S.fog, S.amb, S.rl = 420., .55, 9.; S.sun = unit((.62, -.42, .52)); S.z0, S.fall = 1.75, -.0045; h = S.h0; S.PIV = np.array([*S.P, S.z0 - S.P @ S.P / 12742]); S.D = np.array([0., -1.]); S.n1, S.n2, n3 = noise(S.N, 260, 3), noise(S.N, 22, 4), noise(S.N, 7, 5, 3); S.n3 = n3; z = h * 1000 + 90 * S.n1 + 60 * S.n2; sl = S.slope
        a = mixc([(0, (.10, .145, .045)), (.5, (.15, .18, .065)), (1, (.24, .22, .11))], .5 + .2 * S.n2 + .15 * n3); wood = ss(.16, .34, sl) * ss(1950, 1700, z) + .35 * ss(.3, 1.1, S.n2 + .4 * S.n1) * ss(1900, 1500, z); a = lerp(a, np.float32([.022, .042, .018]), np.clip(wood, 0, .92)); a = lerp(a, mixc([(0, (.13, .13, .07)), (1, (.19, .17, .10))], .5 + .25 * S.n2), ss(1800, 2150, z)); rock = mixc([(0, (.13, .125, .12)), (1, (.27, .255, .235))], .5 + .22 * S.n2 + .15 * n3); a = lerp(a, rock, np.clip(ss(2200, 2600, z) + ss(.75, 1.1, sl), 0, 1)); a = lerp(a, np.float32([.80, .83, .88]), ss(2500, 2950, z - 500 * ss(.7, 1.3, sl) - 110 * np.sign(0))); f = ND.uniform_filter(h, 9); lake = ND.uniform_filter(h * h, 9) - f * f < 4e-9; lab, n = ND.label(lake); sz = np.bincount(lab.ravel()); lake &= sz[lab] > 260; lake = ND.binary_dilation(lake, iterations=4) & (np.abs(h - ND.grey_closing(f, 9)) < .004); a[lake] = (.020, .070, .095); S.wat = lake.astype('f4'); S.al0 = a.astype('f4'); S.hm0 = S.hollow(h, 9); S.hm = S.hm0; S.plane(); S.sim()
    def dir(S, t): a = min(1., max(0., (t - S.T0) / S.TS)); a = S.aim + S.arc * (.5 - a) ; return unit((math.cos(a), math.sin(a), S.fall))
    def plane(S): u = S.gx[None] - S.P[0]; v = S.gy[:, None] - S.P[1]; r = np.hypot(u, v); a = (np.arctan2(v, u) - S.aim + math.pi) % (2 * math.pi) - math.pi; S.tc = np.where((np.abs(a) < S.arc / 2) & (r < S.L), S.T0 + (.5 - a / S.arc) * S.TS, 1e9).astype('f4'); S.pl = (S.z0 + S.fall * r + r * r / 12742).astype('f4'); S.cut = (S.h0 > S.pl) & (S.tc < 1e8)
    def sim(S):
        f = 'out/sb/alpsf.npz'; q = S.Q; n = S.N // q
        if not os.path.exists(f):
            A = lambda a: cv2.resize(a.astype('f4'), (n, n), interpolation=cv2.INTER_AREA); h = A(S.h0) * 1000; pl = A(S.pl) * 1000; tc = cv2.resize(S.tc, (n, n), interpolation=cv2.INTER_NEAREST); cut = (h > pl) & (tc < 1e8); b = np.where(cut, pl, h).astype('f8'); H = (h - b).astype('f8'); rel = ~cut; mu = np.where(cut, .045, .20).astype('f8'); dx = S.cell * q * 1000; hu, hv = np.zeros_like(H), np.zeros_like(H); Y0, X0 = np.mgrid[0:n, 0:n].astype('f8'); B = [np.zeros_like(H) for _ in range(5)]; hold = np.where(cut, 1e3, 0.); K = []; dt = .22; t = 0.; T_ = S.TS * 1.; nx = 0.
            print('cut off: %.0f km3, highest %.0f m above the cut' % (H.sum() * dx * dx / 1e9, H.max()), flush=True); wall = h.copy()
            while t < 150:
                if t >= nx: K.append((t, H.astype('f2'), X0.astype('f4'), Y0.astype('f4'), np.hypot(hu, hv).astype('f4') / np.maximum(H, 1).astype('f4'))); nx += 3.
                flow(b, H, hu, hv, X0, Y0, mu, dx, dt, *B); H, B[0] = B[0], H; hu, B[1] = B[1], hu; hv, B[2] = B[2], hv; X0, B[3] = B[3], X0; Y0, B[4] = B[4], Y0; X0[0], Y0[0] = np.arange(n), 0; t += dt
                if int(t / dt) % 90 == 0: print('%.0f s, fastest %.0f m/s, volume %.0f km3' % (t, (np.hypot(hu, hv) / np.maximum(H, 20))[H > 20].max(), H.sum() * dx * dx / 1e9), flush=True)
            np.savez(f, t=np.array([k[0] for k in K]), H=np.array([k[1] for k in K]), X=np.array([k[2] for k in K]).astype('f2'), Y=np.array([k[3] for k in K]).astype('f2'), V=np.array([k[4] for k in K]).astype('f2'), b=b.astype('f4'), cut=cut)
        z = np.load(f); S.Z = {k: z[k] for k in z.files}; S.S0 = cv2.GaussianBlur(S.h0, (0, 0), 1.2 * q); S.det = (S.h0 - S.S0).astype('f4')
    SPD = 1.
    def state(S, t):      # t up to T0+TS: the swing; then the flow, in real seconds
        up = lambda a, i=cv2.INTER_LINEAR: cv2.resize(a.astype('f4'), (S.N, S.N), interpolation=i); g = t - S.T0 - S.TS; done = S.tc < t
        if g <= 0: he = np.zeros_like(S.heat); e = np.abs(S.h0 - S.pl) / (S.slope * S.cell + .012); he = (np.exp(-(e / 1.3) ** 2) * 5. * done).astype('f4') * (S.h0 > S.pl - .05); S.hm = S.hm0; return S.h0, S.al0, he, S.CU
        Z = S.Z; f = min(g / 3., len(Z['t']) - 1.001); i = int(f); u = f - i; L = lambda k: up(Z[k][i]) * (1 - u) + up(Z[k][i + 1]) * u; H = L('H') / 1000; X, Y = L('X'), L('Y'); q = S.Q; n = S.N // q; gx, gy = np.meshgrid((np.arange(S.N) + .5) / q - .5, (np.arange(S.N) + .5) / q - .5); mx = ((X + .5) * q - .5 + 0).astype('f4'); my = ((Y + .5) * q - .5).astype('f4'); mov = ss(.15, 1.5, np.hypot(X - gx, Y - gy)); lo = ss(.012, .06, H); k = lo * np.maximum(mov, S.cut); b = np.where(S.cut, S.pl, S.h0); det = cv2.remap(S.det, mx, my, cv2.INTER_LINEAR); crumb = (.030 * S.n2 + .034 * S.n3) * np.clip(H * 4, 0, 1)
        h = np.where(S.cut | (H > .004), b + H + k * (det * (1 - .45 * np.clip(mov, 0, 1)) + crumb * mov), S.h0).astype('f4'); al = S.al0 * (1 - 0) ; A2 = cv2.remap(S.al0, mx, my, cv2.INTER_LINEAR); rk = np.clip(mov * (.66 + .30 * S.n2 + .22 * S.n3), 0, .92)[..., None]; rub = np.float32([.155, .135, .118]) * (1 + .30 * S.n2 + .25 * S.n3).clip(.3, 2)[..., None]; A2 = A2 * (1 - rk) + rub * rk; al = lerp(S.al0, A2, k); bare = S.cut * (1 - lo); al = lerp(al, np.float32([.045, .030, .024]), bare); he = bare * (3.8 * math.exp(-g / 90)) + S.cut * np.exp(-H / .03) * .8; S.hm = S.hollow(h, 9); return h, al.astype('f4'), he.astype('f4'), S.CU
K = dict(alps=Alps, canyon=Canyon, florida=Florida)
if __name__ == '__main__':
    n, out, W, ex = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); t0 = time.time(); S = K[n](); print('built', round(time.time() - t0, 1), flush=True)
    for j, a in enumerate(sys.argv[5:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); I = S.render(float(t), (eval(e), eval(g), float(v)), W, W * 9 // 16); x = O.film(O.bloom(I * ex)); cv2.imwrite(f'{out}{j}.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 92]); print('SAVED', j, round(time.time() - t0, 1), flush=True)
