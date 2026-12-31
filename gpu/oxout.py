"""Outdoor sets of long-form #17: a real suburb or city round the fireball.   blender-env python gpu/oxout.py glass|you OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' ..
Metres, x east, y north, measured from the middle of the explosion; t = seconds after it. Blender draws the wreckage lit by sky and fire (linear), oxlook.view() draws fire and dust."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, bpy, oxlook as O, oxsets as OS, nbview as NV, nbmap as NM, t2cview as C; from bkit import *; from tween import between; U = .02
SET = dict(
 melon=dict(map='par', run='melon', fire=os.environ.get('FM_', 'melon'), k=.17, L=150., sky=(34, 235, .10), hz=((.62, .70, .80), .8, 14000.), col=(.42, .38, .30), dk=.35, thr=80.),      # map, simulation of the wreckage, fire, its frames a second, seconds it starts after the blast, extinction, thread size, sky (elevation, bearing of the sun, strength), haze, dust colour
 glass=dict(map='lev', run='glass', fire=os.environ.get('FS', 'street'), k=.62, L=40., sky=(24, 250, .10), hz=((.66, .70, .76), .8, 9000.), col=(.40, .35, .28), dk=.9, thr=26.),
 you=dict(map='chi', run='you', fire=os.environ.get('FD_', 'down'), k=.10, L=260., sky=(20, 235, .10), hz=((.62, .68, .76), .8, 16000.), col=(.38, .35, .31), dk=.10, thr=150.))
class Town(NV.Town):
    def __init__(S, n, run):
        C.MAP = R_ + 'out/nb/map/'; w = C.photo; C.photo = lambda m, half=C.HW, name='ground', **k: w(m, half, name, **k) if not (name == 'far' and m != n + 'w') else w(n + 'w', 30000., 'far', z=-3.); C.City.__init__(S, n, '../nb/c_' + run); C.photo = w; z = S.c; S.cen = z['c']; S.kill = 0
        d = S.t[:, :2] - S.cen; r = np.linalg.norm(d, axis=1); S.tarr = np.interp(r, (np.arange(len(z['TA'])) + .5) * 2., z['TA']); S.tr = r; S.td = (d / np.maximum(r, 1)[:, None]).T; S.tp = np.interp(r, (np.arange(len(z['P'])) + .5) * 2., z['P'])
    def frame(S, f, step):
        f = max(0., min(f, S.n() - 1.01)); z = S.c; d0 = z['dir']; C.City.frame(S, f, step); s = f * S.ft - S.tarr; d = S.td; r = np.random.default_rng(5); n = len(S.t); a, b, c, e = r.random((4, n)); fell = np.clip((S.tp - 7 - 10 * a) / 8, 0, 1); fly = np.clip((S.tp - 24 - 14 * b) / 20, 0, 1); m = np.maximum(0, s - .05 - .10 * b); tau = .10 + .25 * a; run = fly * 60 * (.35 + .6 * c) * (m - tau * (1 - np.exp(-m / tau))) * np.exp(-m / 3); P = S.t.copy(); P[:, 0] += d[0] * run - d[1] * (e - .5) * run * .25; P[:, 1] += d[1] * run + d[0] * (e - .5) * run * .25; P[:, 2] = np.maximum(0, (2 + 8 * a) * np.minimum(1, run / 20) * (1 - m / (1.2 + b)))
        th = np.clip(np.maximum(s, 0) / (.25 + .5 * a), 0, 1) ** 2 * S.tmax * fell + np.clip(np.maximum(s, 0) / .15, 0, 1) * np.exp(-np.maximum(s, 0) / .8) * .35 * np.clip(S.tp / 8, 0, 1); ax = np.c_[-d[1] * th, d[0] * th, 0 * th]; rot = S.rot.copy(); w = s > 0
        if w.any(): rot[w] = (Ro.from_rotvec(ax[w]) * Ro.from_rotvec(np.c_[0 * th[w], 0 * th[w], S.rot[w, 2]])).as_euler('xyz')
        pts(S.ti, P * U, rot, S.th * U, S.tk)
from scipy.spatial.transform import Rotation as Ro
PROP = dict(table=('glass', (234, 194), 0.), picnic=('melon', (194, -74), 0.), street=('you', (-170, -646), 0.))
class Out:
    def __init__(S, n, pct, spp):
        S.prop = PROP.get(n); n = S.prop[0] if S.prop else n; S.K = K = SET[n]; NM.use(K['map']); S.sc, S.co = C.begin(pct, spp); el, az, st = K['sky']; NV.sky(el, 0, st, turb=1.6); C.haze(K['hz'][2], K['hz'][0], K['hz'][1]); NV.Place.sun(S, el, az); S.town = Town(K['map'], K['run']); S.town.fog.put = lambda *a: None; S.F = f"out/ox/{K['fire']}"; S.nf = len([q for q in os.listdir(S.F) if q[0].isdigit()]); S.cache = {}; S.mark = NV.Mark('eiffel', (0, 0), dict(steel=((.20, .115, .06), .55, .3)), NM.way('par')[2]) if n == 'melon' else None
        if S.mark: S.mark.o = S.mark.P.o; S.mark.d0 = float(np.linalg.norm(S.town.cen))
        if S.prop:
            import oxprops as OP, oxmore as OM; at = (S.town.cen[0] + S.prop[1][0], S.town.cen[1] + S.prop[1][1], .03); S.at = np.array(at); q_ = np.linalg.norm(S.town.t[:, :2] - S.at[:2], axis=1) > dict(melon=14, you=17, glass=75)[n]; T_ = S.town; T_.t, T_.th, T_.tarr, T_.rot, T_.tfall, T_.tmax, T_.tk, T_.tr, T_.tp = [v[q_] for v in (T_.t, T_.th, T_.tarr, T_.rot, T_.tfall, T_.tmax, T_.tk, T_.tr, T_.tp)]; T_.td = T_.td[:, q_]; S.co.data.clip_start = .0005; S.sc.cycles.max_bounces = 16; S.sc.cycles.transmission_bounces = 14; S.sc.cycles.transparent_max_bounces = 14; S.sc.cycles.glossy_bounces = 6; S.g = OP.table(at)[1].inputs[1] if n == 'glass' else OM.melon(at)[1].node_tree.nodes['GLOW'].outputs[0] if n == 'melon' else None; S.fig = OP.figure(at)[1] if n == 'you' else None
    def fire(S, t):
        i = min(max(t * 30, 0), S.nf - 1); j = int(round(i)); p = f'{S.F}/{j:04d}.npz'
        if t < 0: return None
        q = O.load(p); q['lo'] = q['lo'] + np.array([*S.town.cen, 0.]); return q
    def draw(S, t, dt, e, g, fov, out, glow=0.):
        K = S.K; T = S.town; c = T.cen; o_ = S.at if S.prop else np.array([*c, 0.]); e, g = np.array(e, float) + o_, np.array(g, float) + o_; T.eye = tuple(e)
        if S.prop:      # the thing itself, just before
            w = glow; T.frame(0, .3); C.look(S.co, e, g, fov)
            if S.fig: import oxprops as OP; OP.setglow(S.fig, 14 * w * w)
            else: S.g.default_value = 60 * w * w
            OS.lamps([((S.at + [0, 0, 1.1 if S.fig else .85 if S.K['run'] == 'glass' else .15]) * U, (.35 if S.fig else .06) * U, np.float32([1, .80, .55]) * w * w * (260 if S.fig else 90) * U * U)] if w > .02 else []); S.sc.frame_set(1); return OS.shoot(S.sc, out)[0]
        if S.mark: tm = t - float(np.interp(S.mark.d0, (np.arange(len(T.c['TA'])) + .5) * 2., T.c['TA'])); S.mark.frame((tm * .42 if tm > 0 else max(-1., tm)) + S.mark.off / 686., dt * .42)
        f = max(0, t) / T.ft; T.frame(f, max(.3, dt / T.ft)); C.look(S.co, e, g, fov); q = S.fire(t); k = K['k']; B = OS.blobs(q, k) if q is not None else []; OS.lamps([(p * U, R * U, w * U * U) for p, R, w in B]); S.sc.frame_set(1); L, z = OS.shoot(S.sc, out); H, W = L.shape[:2]; z = z / U; den = T.x(f, 'den').astype('f4'); den = np.minimum(den, 40 * np.median(den[den > 1e-6]) if (den > 1e-6).any() else 1) * np.clip((1 - np.linspace(0, 1, den.shape[2])) / .45, 0, 1) ** 1.5; [np.multiply(den, np.clip(np.minimum(np.arange(n_), np.arange(n_)[::-1]) / 8, 0, 1).reshape([-1 if a_ == i_ else 1 for i_ in range(3)]), out=den, casting='unsafe') for a_, n_ in ((0, den.shape[0]), (1, den.shape[1]))]; den = den.astype('f4'); pw = float(sum(w[0] for _, _, w in B)); cen = np.average([b[0] for b in B], axis=0, weights=[b[2][0] for b in B]) if B else np.array([*c, 5.]); du = (den, T.c['lo'], float(T.c['h']), K['dk'], K['col'], pw * .5, (*cen, K['thr']))
        q = q or dict(T=np.full((8,) * 3, 290, 'f4'), so=np.zeros((8,) * 3, 'f4'), h=1., lo=np.array([0, 0, -900.]), d0=np.zeros((3, 4, 4, 4), 'f4'), d1=np.zeros((3, 4, 4, 4), 'f4'), wt=1., cyc=np.zeros(2)); lay = lambda qq: O.view(qq, e, g, fov, W, H, k, dep=np.minimum(z, 1e6), sund=S.sd, sun=(1.3, 1.1, .85), sky=(.28, .32, .38), alb=.16, L=K['L'], cold=.8, gself=.22, dust=du); i = t * 30; F, a = between(lambda j: lay(S.fire(j / 30.)), i, S.nf) if 0 < i < S.nf - 1 else lay(q); return L * (1 - a[..., None]) + F
if __name__ == '__main__':
    n, out, pct, spp, ex = sys.argv[1:6]; t0 = time.time(); S = Out(n, int(pct), int(spp)); print('built', round(time.time() - t0), flush=True); X = [float(v) for v in ex.split(',')]
    for j, a in enumerate(sys.argv[6:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); OS.save(S.draw(float(t), 1 / 30, eval(e), eval(g), float(v), out), X[min(j, len(X) - 1)], f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
