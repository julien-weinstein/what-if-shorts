# "Can a water slide launch a whale into the ocean?" (#194): a soft 25 m, 100 t blue whale on slides of any size.  SI units, +x = towards the sea, z up, y across; the slide ends at x = 0.
#   python3 blender/whale_sim.py small|pool|ramp|beach|sea      -> out/wh/NAME.npz (points every 1/60 s)
import sys, os, math, time; R_ = '/home/user/what-if-shorts/'; os.chdir(R_); sys.path[:0] = [R_ + 'blender', R_ + 'long/train']
import numpy as np, core; from core import World, pairs
from breaksheet import Sheets, panel, assemble
# ---- the run loop is core.run with the train swapped for: slide, terrain, water, air
GEN = R_ + 'blender/whale_run.py'
BLOCK = '''        nw = int(tr[0]); np_c = int(tr[1]); Rc = tr[2]; muc = tr[3]; x0 = tr[4]; stp = tr[5]; sea = tr[6]; px0 = tr[7]; px1 = tr[8]; pd = tr[9]; wid = tr[10]; q0 = tr[11]
        if n > nw:      # the whale against walls, floors and slides: its real round outline, not its few points
            lx, hx, lz, ly, hy = 9e9, -9e9, 9e9, 9e9, -9e9
            for i in range(nw): lx = min(lx, X[i, 0]); hx = max(hx, X[i, 0]); lz = min(lz, X[i, 2]); ly = min(ly, X[i, 1]); hy = max(hy, X[i, 1])
            for i in range(nw, n):
                if X[i, 0] < lx - 1.2 or X[i, 0] > hx + 1.2 or X[i, 1] < ly - .6 or X[i, 1] > hy + .6 or X[i, 2] < lz - 1.: continue
                bd = 9e9; bg = 0; bt = 0.
                for g in range(nw // 9 - 1):
                    a, b = 9 * g + 4, 9 * g + 13; e0, e1, e2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; ll = e0 * e0 + e1 * e1 + e2 * e2 + 1e-9; t = ((X[i, 0] - X[a, 0]) * e0 + (X[i, 1] - X[a, 1]) * e1 + (X[i, 2] - X[a, 2]) * e2) / ll; t = min(1.35 if g == nw // 9 - 2 else 1., max(-.35 if g == 0 else 0., t)); d = (X[i, 0] - X[a, 0] - t * e0) ** 2 + (X[i, 1] - X[a, 1] - t * e1) ** 2 + (X[i, 2] - X[a, 2] - t * e2) ** 2
                    if d < bd: bd = d; bg = g; bt = t
                a, b = 9 * bg, 9 * bg + 9; t = min(1., max(0., bt)); W_ = np.zeros(3); H_ = np.zeros(3); D_ = np.zeros(3); wl2 = 0.; hl2 = 0.
                for c in range(3): W_[c] = .5 * ((1 - t) * (X[a + 7, c] - X[a + 1, c]) + t * (X[b + 7, c] - X[b + 1, c])); H_[c] = .5 * ((1 - t) * (X[a + 5, c] - X[a + 3, c]) + t * (X[b + 5, c] - X[b + 3, c])); D_[c] = X[i, c] - (1 - bt) * X[a + 4, c] - bt * X[b + 4, c]; wl2 += W_[c] ** 2; hl2 += H_[c] ** 2
                yy = (D_[0] * W_[0] + D_[1] * W_[1] + D_[2] * W_[2]) / wl2; zz = (D_[0] * H_[0] + D_[1] * H_[1] + D_[2] * H_[2]) / hl2; q = math.sqrt(yy * yy + zz * zz); cap_ = 1. if 0 <= bt <= 1 else math.sqrt(max(0., 1 - (max(-bt, bt - 1) / .35) ** 2))
                if q < cap_ and bd < 9.:
                    f = min((cap_ - q) / max(q, .15), 1.); mr = 0.; mx = 1.1 * dt * math.sqrt(V[a + 4, 0] ** 2 + V[a + 4, 1] ** 2 + V[a + 4, 2] ** 2) + .4 * dt
                    for c in range(3): W_[c] = f * (yy * W_[c] + zz * H_[c])
                    fl = math.sqrt(W_[0] ** 2 + W_[1] ** 2 + W_[2] ** 2) + 1e-12; fl = min(1., mx / fl)
                    for c in range(3): W_[c] *= fl
                    if not act[i]: act[i] = True; w[i] = 1 / m[i]; continue
                    for j in range(a, b + 9): mr += m[j]
                    for c in range(3):
                        mv = W_[c] + .25 * ((X[a + 4, c] - Y[a + 4, c]) - (X[i, c] - Y[i, c])); X[i, c] += mv
                        for j in range(a, b + 9): X[j, c] -= mv * m[i] / mr
        for i in range(n):
            if not act[i]: continue
            x, y, z = X[i]; sp = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2)
            if i < nw:      # air and water on the whale
                wl = -9e9
                if x > sea: wl = -.6
                elif px0 < x < px1 and abs(y) < wid: wl = -.3
                sub = min(1., max(0., (wl - z) / 1.2 + .5)) if wl > -1e9 else 0.
                k = .5 * (1.2 * .16 + 1000. * .55 * sub) * tr[12 + i] / m[i]; f = 1 / (1 + k * sp * dt)
                for c in range(3): X[i, c] = Y[i, c] + (X[i, c] - Y[i, c]) * f
                X[i, 2] += 9.81 * 1.02 * sub * dt * dt
            if np_c > 1:      # the slide: a round trough along the profile
                o = 12 + nw; s_ = int((X[i, 0] - x0) / stp)
                if 0 <= s_ < np_c - 1 and (i < nw):
                    j = s_      # nearest point of the profile, walking downhill in distance
                    for _ in range(400):
                        a = o + 4 * j; e0, e1 = X[i, 0] - tr[a], X[i, 2] - tr[a + 1]; t = e0 * tr[a + 2] + e1 * tr[a + 3]
                        if t > .6 and j < np_c - 1: j += 1
                        elif t < -.6 and j > 0: j -= 1
                        else: break
                    a = o + 4 * j; tx, tz = tr[a + 2], tr[a + 3]; e0, e1 = X[i, 0] - tr[a], X[i, 2] - tr[a + 1]; t = e0 * tx + e1 * tz
                    if abs(t) < 1.6:
                        h = -e0 * tz + e1 * tx; yy = X[i, 1]; R = Rc - .25; hh = min(h - Rc, 0.); rr = math.sqrt(yy * yy + hh * hh)
                        if rr > R and h > -4.:
                            dn = rr - R; ny, nh = -yy / rr, -hh / rr; X[i, 1] += ny * dn; X[i, 0] += -tz * nh * dn; X[i, 2] += tx * nh * dn
                            u0, u1, u2 = X[i, 0] - Y[i, 0], X[i, 1] - Y[i, 1], X[i, 2] - Y[i, 2]; un = -u0 * tz * nh + u2 * tx * nh + u1 * ny; u0 -= un * -tz * nh; u1 -= un * ny; u2 -= un * tx * nh; ut = math.sqrt(u0 * u0 + u1 * u1 + u2 * u2) + 1e-12; g = min(1., muc * dn / ut); X[i, 0] -= g * u0; X[i, 1] -= g * u1; X[i, 2] -= g * u2
            x, y, z = X[i]; zg = 0.; b_ = bo      # terrain
            if x > q0: zg = -.02 * (x - q0) if x < sea else max(-.02 * (sea - q0) - .10 * (x - sea), -60.); b_ = .55
            if px0 < x < px1 and abs(y) < wid: zg = -pd
            zg += (r[i] * .5 if i >= nw else .25)
            if z < zg:
                if zg - z > 1.5 and i < nw and x > px1 - 3 and x < px1 + 3: X[i, 0] = Y[i, 0]      # far wall of the pool
                else:
                    dn = zg - z; X[i, 2] = zg; vx, vy = X[i, 0] - Y[i, 0], X[i, 1] - Y[i, 1]; t = math.sqrt(vx * vx + vy * vy) + 1e-12; k = min(1., b_ * dn / t); X[i, 0] -= vx * k; X[i, 1] -= vy * k
'''
def gen():
    s = open(core.__file__).read(); a = s.index('@njit(**FM_)\ndef lk'); b = s.index('class World:'); q = s[a:b]; i = q.index('        P = 0.\n'); j = q.index('        for i in range(n):\n            if act[i]:\n                for c in range(3): V[i, c]'); q = q[:i] + BLOCK + q[j:]
    q = q.replace('        tr[1] -= P / tr[2] if tr[4] > 0 else 0.\n', '').replace("        tr[0] += tr[1] * dt; tr[1] += tr[3] / tr[2] * dt\n", '').replace('                    tr[5] += m[i]\n', ''); k = q.index('    for q in range(len(J)):\n        for z in range(2)')
    q = q[:k].rstrip() + '''
        for e in range(ne):      # flesh is not a spring: neighbours share their relative speed along the link
            a, b = E[e]; d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9; vr = ((V[b, 0] - V[a, 0]) * d0 + (V[b, 1] - V[a, 1]) * d1 + (V[b, 2] - V[a, 2]) * d2) / l * dmp / (1 / m[a] + 1 / m[b]) / l
            V[a, 0] += vr * d0 / m[a]; V[a, 1] += vr * d1 / m[a]; V[a, 2] += vr * d2 / m[a]; V[b, 0] -= vr * d0 / m[b]; V[b, 1] -= vr * d1 / m[b]; V[b, 2] -= vr * d2 / m[b]
''' + q[k:]
    q = q.replace('deep, ground=True)', 'deep, ne, dmp)'); assert BLOCK[:60] in q and 'tr[4]' in q
    t = '# made by whale_sim.py from long/train/core.py: do not edit\nimport math\nimport numpy as np; from numba import njit\nFM_ = dict(cache=True, fastmath=True)\n' + q
    if not os.path.exists(GEN) or open(GEN).read() != t: open(GEN, 'w').write(t)
gen(); from whale_run import run
# ---- the whale: 25 m, 100 t.  s = metres from the nose
LEN = 25.; S_ = np.array([0, 1., 3, 6, 9, 12, 15, 18, 20.5, 22.6, 23.6, 24.6, 25.]); HWID = np.array([.25, .95, 1.55, 1.90, 2.05, 2.0, 1.70, 1.15, .72, .42, .34, .16, .05]); TOP = np.array([.20, .50, .85, 1.15, 1.45, 1.55, 1.45, 1.10, .80, .55, .42, .2, .1]); BOT = np.array([-.35, -1.0, -1.70, -2.05, -2.10, -1.90, -1.45, -.85, -.45, -.18, -.02, .02, .04])
NS = 17; ST = np.linspace(.5, 24.2, NS); NY, NZ = 3, 3
def cage():      # soft body: 17 rings of 3 x 3 points, the last two spread into the flukes
    X = []
    for i, s in enumerate(ST):
        w, t, b = (np.interp(s, S_, q) for q in (HWID, TOP, BOT)); w = w * .92 if s < 22.8 else 2.1 if i == NS - 1 else .9; k = .9
        for y in (-1, 0, 1):
            for z in (-1, 0, 1): X.append((-s, y * w * (1. if z == 0 else .72), (t + b) / 2 + z * (t - b) / 2 * k * (1. if y == 0 else .72) if s < 23.5 else (t + b) / 2 + z * .18))
    return np.array(X) + [LEN / 2, 0, 0]
def links():
    I = np.arange(NS * NY * NZ).reshape(NS, NY, NZ); E = []
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1), (1, 1, 1), (1, -1, 1), (1, 1, -1), (1, -1, -1), (2, 0, 0), (0, 2, 0), (0, 0, 2)):
        n = I.shape; a = I[tuple(slice(max(0, -q), k - max(0, q)) for q, k in zip(d, n))]; b = I[tuple(slice(max(0, q), k - max(0, -q)) for q, k in zip(d, n))]; E.append(np.stack([a.ravel(), b.ravel()], 1))
    return np.concatenate(E)
def ringmass(): a = np.interp(ST, S_, HWID) * (np.interp(ST, S_, TOP) - np.interp(ST, S_, BOT)); a = np.maximum(a, .35); return np.repeat(a / a.sum() * 1e5 / 9, 9)
WX, WE, WM = cage(), links(), ringmass()
def whale(W, at, pitch=0., V=(0, 0, 0)):
    c, s = math.cos(pitch), math.sin(pitch); X = WX @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) + at; l = np.linalg.norm(WX[WE[:, 0]] - WX[WE[:, 1]], axis=1); E = 4e6; al = l / (E * .9)      # blubber and muscle on a stiff spine
    sp = (np.isin(WE[:, 0] % 9, (4,)) & np.isin(WE[:, 1] % 9, (4,))); al[sp] /= 50; W.add(X, WM, 0., E=WE, lo=.55, hi=9., al=al, awake=True, V=np.array(V, float)); W.meta['whale'] = (0, len(X))
def profile(H, lip=None, dn=55., up=38., R1=None, R2=None, flat=30., straight=34., ds=.5):      # centre line of the slide's floor from the start (height H) to the lip (height `lip`, x = 0)
    dn, up = math.radians(dn), math.radians(up); R1 = R1 or max(14., .06 * H); R2 = R2 or max(28., .27 * H); lip = R2 * (1 - math.cos(up)) + straight * math.sin(up) + 4. if lip is None else lip
    drop = R1 * (1 - math.cos(dn)) + R2 * (1 - math.cos(dn)) - R2 * (1 - math.cos(up)) - straight * math.sin(up); L = (H - lip - drop) / math.sin(dn); assert L > 0, L
    A = np.concatenate([np.zeros(int(flat / ds)), -np.linspace(0, dn, max(2, int(R1 * dn / ds))), np.full(int(L / ds), -dn), np.linspace(-dn, up, int(R2 * (dn + up) / ds)), np.full(int(straight / ds), up)]) if up != 0 else np.concatenate([np.zeros(int(flat / ds)), -np.linspace(0, dn, max(2, int(R1 * dn / ds))), np.full(int(L / ds), -dn), np.linspace(-dn, 0, int(R2 * dn / ds)), np.zeros(int(straight / ds))])
    x = np.cumsum(np.cos(A) * ds); z = np.cumsum(np.sin(A) * ds); x -= x[-1]; z += lip - z[-1]; return np.stack([x, z, np.cos(A), np.sin(A)], 1)
def go(name, W, T, prof=None, Rc=3.0, mu=.02, dt=1 / 3000, fps=60, bo=.45, pool=(9e9, 9e9, 0., 0.), sea=9e9, sand=9e9, fri=.1, stop=None, until=None, damp=.06, quiet=False, it=2, wake=.15, rel=1.0, cap=400.):
    W.ready(); nw = W.meta['whale'][1]; a = np.full(nw, 9. / nw * 1.0); a[-9:] *= 2.2; P = np.zeros((1, 4)) if prof is None else prof.copy(); ne = len(WE)
    # table indexed by x: the profile is resampled so that the guess from x is close
    tr = np.concatenate([[nw, len(P) if prof is not None else 0, Rc, mu, P[0, 0], max(1e-3, (P[-1, 0] - P[0, 0]) / max(1, len(P) - 1)), sea, pool[0], pool[1], pool[2], pool[3], sand], a, P.ravel()]); ns = round(1 / fps / dt); dt = 1 / fps / ns; PR = np.zeros((max(40 * W.n, 10), 2), 'i4'); cell = max(.1, 2.05 * W.r.max()); O, t0 = [], time.time(); K = 5; m = W.m[:nw]
    for f in range(int(T * fps) + 1):
        O.append(W.X.astype('f4')); c = (m[:, None] * W.X[:nw]).sum(0) / m.sum(); v = (m[:, None] * W.V[:nw]).sum(0) / m.sum()
        for q in range(0, ns, K):
            k = pairs(W.X, W.r, W.grp, W.act, cell, PR) if W.r.max() > 0 else 0; run(W.X, W.V, W.X0, W.m, W.act, W.r, W.E, W.L, W.L0, W.F, W.lo, W.hi, W.al, W.ok, W.J, W.JL, W.JF, W.JB, W.jo, W.le, PR, k, tr, dt, min(K, ns - q), it, W.wake, fri, bo, .2, W.rest, cap, 3., ne, damp)
        if W.n > nw: co = np.unique(W.co[W.act]); W.hit[co] = np.minimum(W.hit[co], f / fps); W.act |= f / fps > W.hit[W.co] + rel
        if not quiet and f % 30 == 0: ax = W.X[:9].mean(0) - W.X[nw - 9:nw].mean(0); print(f'{name} t {f / fps:5.1f}  x {c[0]:7.1f} y {c[1]:5.1f} z {c[2]:6.1f}  v {np.linalg.norm(v):6.1f} m/s  pitch {math.degrees(math.asin(ax[2] / np.linalg.norm(ax))):4.0f}  length {np.linalg.norm(ax):.1f}  seams {W.jo.mean() if len(W.jo) else 1:.2f} awake {W.act.mean():.2f} fastest {np.percentile(np.linalg.norm(W.V, axis=1), 99):.0f}  {time.time() - t0:.0f}s', flush=True)
        if not np.isfinite(W.X).all(): raise SystemExit('blew up')
        if until and until(c, v, f / fps): break
    np.savez(f'out/wh/{name}{os.environ.get("TAG", "")}.npz', X=np.array(O), fps=fps, meta=np.array(W.meta, object), prof=P, ok=W.ok); print(f'== {name} ended t {f / fps:.1f} at x {c[0]:.1f} z {c[2]:.1f} v {np.linalg.norm(v):.1f}', flush=True); return W, np.array(O)
def onslide(W, P, s=20.): i = int(s / .5); whale(W, (P[i, 0], 0, P[i, 1] + 2.45), V=(3., 0, 0))
SEA, SAND = 712., 640.
def small_():      # an ordinary 5 m slide: kinds 0 chute, 1 tower panels, 2 posts, 3 canopy
    g = np.random.default_rng(3); A = []; h = .28; L = 9.6; p, t = panel((0, 0, 0), (L, 0, 0), (0, 2.4, 0), h, g); u = p[:, 0] / L; a = (p[:, 1] / 2.4 - .5) * math.pi * 1.15; z = 4.4 - 3.9 * (u ** 1.0) + .55 * np.maximum(0, u - .75) ** 1 * 2.2; A.append((np.stack([-4 + p[:, 0], .75 * np.sin(a), z + .75 * (1 - np.cos(a))], 1), t, 0))
    for y in (-1.1, 1.1): A.append((*panel((-6.4, y, 4.4), (2.4, 0, 0), (0, 0, 1.1), h, g), 1))
    A.append((*panel((-6.4, -1.1, 4.4), (2.4, 0, 0), (0, 2.2, 0), h, g), 1)); A.append((*panel((-6.4, -1.1, 0), (0, 2.2, 0), (0, 0, 5.5), h, g), 1))
    for x in (-6.35, -4.05):
        for y in (-1.1, 1.1): A.append((*panel((x, y - .09, 0), (0, .18, 0), (0, 0, 7.0), .2, g), 2))
    for x in (-1., 2.5): zc = 4.4 - 3.9 * (x + 4) / L; [A.append((*panel((x, y - .06, 0), (0, .12, 0), (0, 0, zc + .3), .2, g), 2)) for y in (-.6, .6)]
    p, t = panel((-6.7, -1.45, 7.), (3., 0, 0), (0, 2.9, 0), h, g); p[:, 2] += .9 * (1 - np.maximum(abs(p[:, 0] + 5.2) / 1.5, abs(p[:, 1]) / 1.45)); A.append((p, t, 3)); P, T, K = assemble(A, .03); ma = {0: 9., 1: 12., 2: 60., 3: 6.}; return Sheets(P, T, K, ma, {0: 4e5 / 9, 1: 3e5 / 12, 2: 9e5 / 60, 3: 2e5 / 6}, .8, 26.)
HOT = (222., -26., 26., 52., 43.2)      # x, y, depth, width, height of the hotel (12 floors of 3.6 m)
def hotel():      # kinds 0 long facades, 1 end walls, 2 roof, 3 floors, 4 room walls
    g = np.random.default_rng(4); x, y, dx, dy, H = HOT; h = 2.0; A = [(*panel((x + q, y, 0), (0, dy, 0), (0, 0, H), h, g), 0) for q in (0, dx)] + [(*panel((x, y + q, 0), (dx, 0, 0), (0, 0, H), h, g), 1) for q in (0, dy)] + [(*panel((x, y, H), (dx, 0, 0), (0, dy, 0), h, g), 2)]
    A += [(*panel((x, y, 3.6 * k), (dx, 0, 0), (0, dy, 0), 2.3, g), 3) for k in range(1, 12)] + [(*panel((x, y + q, 0), (dx, 0, 0), (0, 0, H), 2.6, g), 4) for q in (10.4, 20.8, 31.2, 41.6)]
    P, T, K = assemble(A, .5); ma = {0: 220., 1: 300., 2: 350., 3: 350., 4: 180.}; return Sheets(P, T, K, ma, {k: float(os.environ.get('CK', 1e7)) * f / ma[k] for k, f in ((0, .5), (1, 1.), (2, 1.6), (3, 1.6), (4, .7))}, .12, 5.)
def test():      # known cases: free fall, lying still on the ground, no-friction slide speed = sqrt(2 g h)
    W = World(); whale(W, (0, 0, 60.)); W, O = go('t1', W, 3., quiet=True); print('free fall 3 s', O[0][:, 2].mean() - O[-1][:, 2].mean(), 'theory', .5 * 9.81 * 9, '(less a little for air)')
    W = World(); whale(W, (0, 0, 2.6)); W, O = go('t2', W, 4., quiet=True); print('at rest: speed', np.abs(W.V).max(), 'height', np.ptp(O[0], 0), '->', np.ptp(O[-1], 0))
    P = profile(100.); W = World(); onslide(W, P); W, O = go('t3', W, 14., P, mu=0., quiet=True, until=lambda c, v, t: c[0] > 0); v = np.linalg.norm((W.m[:, None] * W.V).sum(0) / W.m.sum()); print('no friction: speed', v, 'theory', math.sqrt(2 * 9.81 * (O[0][:, 2].mean() - O[-1][:, 2].mean()) + 9))
def main(k):
    W = World(wake=.15); rest = lambda t0: (lambda c, v, t: t > t0 and np.linalg.norm(v) < .15)
    if k == 'small': whale(W, (1., 0, 10.2), V=(0, 0, -3.)); W.sheets(small_(), 0., 'slide'); return go('small', W, 4.5, bo=.6, rel=.5, it=2)
    if k == 'pool': P = profile(46., 5., up=-22., flat=30., straight=12.); onslide(W, P); return go('pool', W, 22., P, pool=(1., 51., 3., 12.5), until=rest(8.))
    H = dict(ramp=float(os.environ.get('HR', 180)), beach=float(os.environ.get('HB', 352)), sea=1000.)[k]; P = profile(H); onslide(W, P)
    if k == 'ramp': W.sheets(hotel(), 0., 'hotel')
    if k == 'ramp': W.wake = .6
    return go(k, W, 70., P, rel=99., dt=1 / 2400, sea=SEA, sand=SAND, until=rest(12.) if k != 'sea' else (lambda c, v, t: c[2] < -25))
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'test': test()
    if k in ('small', 'pool', 'ramp', 'beach', 'sea'): main(k)
    if k == 'range':
        for H in map(float, sys.argv[2:]): P = profile(H); W = World(); onslide(W, P); W, O = go('range', W, 60., P, quiet=True, dt=1 / 2400, sea=SEA, sand=SAND, until=lambda c, v, t: t > 4 and (c[2] < -1 or np.linalg.norm(v) < .2)); c = O[:, :, :].mean(1); i = c[:, 0].searchsorted(5); j = i + np.flatnonzero(c[i:, 2] < 3)[0]; print(f'H {H}: slide length x {P[0, 0]:.0f}, lip {P[-1, 1]:.0f} m high, speed {np.linalg.norm(c[i + 1] - c[i]) * 60:.1f}, peak {c[i:, 2].max():.0f}, down at x {c[j, 0]:.0f} after {(j - i) / 60:.1f} s, stops {c[-1, 0]:.0f}', flush=True)
