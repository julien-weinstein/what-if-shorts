"""Places of long-form #16: real ground, the simulated city, the simulated landmark, then the wall of dust.   blender-env python gpu/nbview.py PLACE OUT PCT SPP 'T|ex,ey,ez:tx,ty,tz:FOV' ..
Metres from the landmark, x east, y north. T = real seconds, 0 = the front reaches the landmark."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; os.chdir(R_); sys.path[:0] = [H_, R_ + 'blender']
import numpy as np, bpy, t2cview as C, nbmap as NM, nbwall as NW; from bkit import *; from bview import solid2, flat, haze; from scipy.spatial.transform import Rotation as Ro, Slerp; import cview as CV, build as B
U = C.U; US = 680.4; UM = 425.3
# sky (sun height, compass, strength), haze, dust colour, wall: lag, height factor, thickness
LOOK = dict(par=dict(sky=(40, 245, .09), hz=((.62, .68, .76), .7, 14000.), col=(.33, .285, .235), wall=dict(lag=230., hk=1.15, k=.024), sun=(1.15, 1.0, .82), amb=(.20, .235, .29)),
 giz=dict(sky=(20, 282, .085), hz=((.74, .66, .52), .7, 11000.), col=(.50, .37, .22), wall=dict(lag=330., hk=1.1, k=.022), sun=(1.5, 1.15, .78), amb=(.28, .29, .33)),
 chi=dict(sky=(17, 72, .085), hz=((.66, .66, .68), .7, 13000.), col=(.40, .35, .30), wall=dict(lag=260., hk=1.0, k=.020), sun=(1.35, 1.1, .82), amb=(.26, .30, .37)),
 lev=dict(sky=(24, 78, .09), hz=((.62, .68, .76), .8, 9000.), col=(.36, .29, .21), wall=dict(lag=55., hk=.8, k=.022), sun=(1.4, 1.2, .95), amb=(.28, .33, .42)),
 sfo=dict(sky=(8, 62, .075), hz=((.78, .62, .50), .7, 15000.), col=(.60, .58, .57), wall=dict(lag=260., hk=.7, k=.014), sun=(1.6, 1.0, .62), amb=(.26, .28, .36)),
 dxb=dict(sky=(2.5, 296, .06), hz=((.50, .34, .28), .6, 13000.), col=(.46, .34, .23), wall=dict(lag=300., hk=1.1, k=.020), sun=(1.0, .50, .26), amb=(.16, .16, .22)),
 per=dict(sky=(20, 40, .08), hz=((.6, .66, .74), .6, 13000.), col=(.42, .33, .24), wall=dict(lag=260., hk=1., k=.02), sun=(1.4, 1.2, .95), amb=(.27, .32, .4)))
LAND = dict(par=[('eiffel', (0, 0), dict(steel=((.20, .115, .06), .55, .3)))], sfo=[('bridge', (0, 0), dict(steel=((.52, .085, .035), .5, .1)))], giz=[('pyramid', (0, 0), dict(slab=None))], dxb=[('burj', (0, 0), dict(steel=((.55, .57, .6), .3, .9)))])
WALLS = dict(par=[((.56, .50, .39), .055, .046), ((.50, .45, .36), .055, .046), ((.60, .54, .43), .055, .046), ((.47, .42, .34), .055, .046), ((.55, .50, .42), .06, .05)],
 giz=[((.42, .30, .20), .06, .05), ((.38, .25, .16), .06, .05), ((.47, .36, .25), .06, .05), ((.36, .22, .14), .06, .05), ((.50, .41, .30), .06, .05)])
class Mark:      # a landmark from gpu/nbsim.py, turned into the direction of the wave
    def __init__(S, run, at, M, dr):
        S.d = 'out/nb/' + run; S.G = dict(np.load(S.d + '/geo.npz')); S.n = len([q for q in os.listdir(S.d) if q[0].isdigit()]); import wview as WV; P = WV.bigpal(); P['glass'] = CV.palette()['glass'] if run != 'burj' else mat('bglass', (.16, .22, .27), .08, .85)[0]
        for k, v in M.items(): P[k] = WV.stonemat((.56, .45, .30)) if v is None else mat('m' + k, *v)[0]
        S.P = CV.Parts(S.G, P, name=run); o = S.P.o; o.scale = (U, U, U); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.atan2(dr[1], dr[0])); o.location = (at[0] * U, at[1] * U, 0); S.off = float(np.dot(at, dr)); S.ca = {}
    def ld(S, i):
        if i not in S.ca:
            if len(S.ca) > 3: S.ca.clear()
            z = np.load(f'{S.d}/{i:04d}.npz'); S.ca[i] = (z['x'], z['q'])
        return S.ca[i]
    def at(S, f):
        f = max(0., min(f, S.n - 1.001)); i = int(f); u = f - i; (a, p), (b, q) = S.ld(i), S.ld(i + 1); q = np.where((p * q).sum(1, keepdims=True) < 0, -q, q); r = p * (1 - u) + q * u; return a * (1 - u) + b * u, r / np.linalg.norm(r, axis=1, keepdims=True)
    def frame(S, t, dt): s0, FT = float(S.G['s0']), float(S.G['FT']); f = (t - S.off / US - s0 / US) / FT; g = dt / FT; S.P.set(*S.at(f - g / 2), *S.at(f + g / 2)); S.f = f
class Town(C.City):
    def __init__(S, n): C.MAP = R_ + 'out/nb/map/'; w = C.photo; C.photo = lambda m, half=C.HW, name='ground', **k: w(m, half, name, **{**k, 'gain': GAIN.get(n, 1.)}) if not (name == 'far' and m != n + 'w') else w(n + 'w', 30000., 'far', z=-3., gain=GAIN.get(n, 1.)); super().__init__(n, '../nb/c_' + n); C.photo = w
    def planks(S, i):      # what tears loose breaks up: wooden panels into boards, walls and floors into uneven chunks, never whole square cards
        if len(i): S.big = False; return super().planks(i)
        k = S.kd; i = np.flatnonzero(np.isin(k, (1, 2, 5)) & (S.Z.min(1) < 1.5) | (k == 4)); S.big = True; r = np.random.default_rng(21); Z = S.Z[i]; m = len(i); th = Z.argmin(1); A, B_ = (th + 1) % 3, (th + 2) % 3; a = np.arange(m); sw = Z[a, A] < Z[a, B_]; L, O = np.where(sw, B_, A), np.where(sw, A, B_); nu, nv = 4, 2; n = nu * nv; S.pi = i; B = np.zeros((m, n, 3)); D = np.zeros((m, n, 3))
        cu = np.sort(np.c_[np.zeros(m), (np.arange(1, nu) + r.uniform(-.38, .38, (m, nu - 1))) / nu, np.ones(m)], 1)
        for u in range(nu):
            v = r.uniform(.25, .75, m)
            for q in range(nv): j = u * nv + q; lo, hi = (0 * v, v) if q == 0 else (v, 0 * v + 1); B[a, j, L], B[a, j, O], B[a, j, th] = Z[a, L] * (cu[:, u + 1] - cu[:, u]), Z[a, O] * (hi - lo), Z[a, th]; D[a, j, L], D[a, j, O] = Z[a, L] * ((cu[:, u + 1] + cu[:, u]) / 2 - .5), Z[a, O] * ((hi + lo) / 2 - .5)
        S.pb, S.pd, S.pq, S.pr = B, D, r.uniform(.22, .85, (m, n, 3)), r.normal(0, 1, (m, n, 3)) * .55; sz = Z.max(1)[:, None, None]; S.pt = r.normal(0, 1, (m, n, 3)) * [.75, .75, .5] * sz; S.pth = th; S.trav = 30.; q = m * n; w = S.o.data; mt = np.zeros(6 * len(k), 'i4'); w.polygons.foreach_get('material_index', mt); c = mt.reshape(-1, 6)[i]; S.pl = mesh('boards', np.zeros((8 * q, 3)), (C.FC[None] + 8 * np.arange(q)[:, None, None]).reshape(-1, 4), w.materials[0]); [S.pl.data.materials.append(x) for x in list(w.materials)[1:]]; S.pl.data.polygons.foreach_set('material_index', np.repeat(c, n, 0).ravel().astype('i4'))
        V = S.pbox(S.A0[i], S.X[i]); C.attr(S.pl, 'rest', (V * U).reshape(-1, 3).astype('f4'), 'FLOAT_VECTOR'); C.attr(S.pl, 'hit', np.ones(8 * q, 'f4')); ro = np.zeros(8 * len(k) * 4, 'f4'); S.o.data.attributes['roof'].data.foreach_get('color', ro); C.attr(S.pl, 'roof', np.repeat(ro.reshape(-1, 8, 4)[i][:, None], n, 1).reshape(-1, 4), 'FLOAT_COLOR')
    def pbox(S, a, x):
        if not S.big: return super().pbox(a, x)
        g = np.clip((np.linalg.norm(x - S.X[S.pi], axis=1) - .5) / S.trav, 0, 1)[:, None, None]; m, n = S.pb.shape[:2]; sh = 1 - np.minimum(1, g * 2.2) * (1 - S.pq); np.put_along_axis(sh, np.broadcast_to(S.pth[:, None, None], (m, n, 1)), 1., 2); R = Ro.from_rotvec(np.repeat(a, n, 0)); V = np.einsum('nij,nkj->nki', (R * Ro.from_rotvec((S.pr * g).reshape(-1, 3))).as_matrix(), C.CN[None] * (S.pb * sh).reshape(-1, 1, 3)) + (R.apply((S.pd + S.pt * g ** 1.2).reshape(-1, 3)) + np.repeat(x, n, 0))[:, None]; V[..., 2] += np.maximum(0, .05 - V[..., 2].min(1))[:, None]; return V
    def frame(S, f, step):      # trees: snapped at once, then stripped and carried off by the wind
        S.tfall = np.full(len(S.t), .12); super().frame(f, step); s = f * S.ft - S.tarr; k = s > -.02; d = S.c['dir']; r = np.random.default_rng(5); n = len(S.t); a, b, c, e = r.random((4, n)); tau = .10 + .25 * a; m = np.maximum(0, s - .05 - .10 * b); go = m > 0; run = 400 * (.35 + .6 * c) * (m - tau * (1 - np.exp(-m / tau))); P = S.t.copy(); P[:, 0] += d[0] * run - d[1] * (e - .5) * run * .25; P[:, 1] += d[1] * run + d[0] * (e - .5) * run * .25; P[:, 2] = np.maximum(0, (3 + 16 * a) * np.minimum(1, run / 40) * (1 - m / (1.2 + b)))
        th = np.clip(s / .12, 0, 1) ** 2 * S.tmax + go * run * .02 * (b - .3); ax = np.c_[-d[1] * th, d[0] * th, 0 * th]; rot = S.rot.copy(); w = s > 0
        if w.any(): rot[w] = (Ro.from_rotvec(ax[w]) * Ro.from_rotvec(np.c_[0 * th[w], 0 * th[w], S.rot[w, 2]])).as_euler('xyz')
        pts(S.ti, P * U, rot, S.th * U * (1 - .65 * np.clip(run / 60, 0, 1)) * (run < 900), S.tk)
GAIN = dict(giz=.62, dxb=.7, per=.8)
class Place:
    def __init__(S, n, pct, spp, look=None):
        S.n = n; S.K = LOOK[look or n]; S.dr = NM.way(n)[2]; NM.use(n); S.sc, S.co = C.begin(pct, spp); el, rot, st = S.K['sky']; sky(el, 0, st, turb=1.6); C.haze(S.K['hz'][2], S.K['hz'][0], S.K['hz'][1]); S.sun(el, rot); S.town = None
        if os.path.exists(f'out/nb/c_{n}/city.npz'): S.town = Town(n); S.walls(); z = S.town.c; S.s0, S.U, S.FT = float(z['s0']), float(z['front']), float(z['FT'])
        else: C.MAP = R_ + 'out/nb/map/'; h = NM.HALF.get(n, (6000, 5))[0]; C.photo(n, h, gain=GAIN.get(n, 1.)); C.photo(n + 'w', 30000., 'far', z=-3., gain=GAIN.get(n, 1.))
        S.marks = [Mark(r, a, m, S.dr) for r, a, m in LAND.get(n, []) if os.path.exists(f'out/nb/{r}/geo.npz')]
    def walls(S):
        for i, a in enumerate(WALLS.get(S.n, [])):
            m = C.LV.win(f'nw{i}', *a[:1], w=a[1], h=a[2], **({'glass': a[3]} if len(a) > 3 else {}))
            for o in (S.town.o, S.town.pl): o.data.materials[i] = m
    def sun(S, el, az):      # sun at compass bearing az
        a, e = math.radians(90 - az), math.radians(el); S.sd = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); from mathutils import Vector
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(S.sd).to_track_quat('Z', 'Y')
        for q in bpy.context.scene.world.node_tree.nodes:
            if q.type == 'TEX_SKY': q.sun_rotation = math.radians(az)
    def frame(S, t, dt):
        if S.town: f = (t * S.U - S.s0) / S.U / S.FT; S.town.fog.put = lambda *a: None; S.town.frame(f, max(.3, dt / S.FT)); d = S.town.x(max(0., f), 'den'); S.den = (np.clip(d * S.K.get('dk', 9.), 0, 1), S.town.c['lo'], float(S.town.c['h']))
        [m.frame(t, dt) for m in S.marks]
    def draw(S, t, dt, e, g, fov, blender, **w):
        S.frame(t, dt); C.look(S.co, e, g, fov); S.sc.frame_set(1); L, z = blender(); K = S.K; w = {**K['wall'], **w}; return NW.wall(L, z / U, e, g, fov, S.dr, US * t, t, sund=S.sd, sun=K['sun'], sky=K['amb'], col=K['col'], um=UM, den=getattr(S, 'den', None), **w)
if __name__ == '__main__':
    n, out, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); import t2shoot as T; D = T.Draw(pct, spp); t0 = time.time(); P = Place(n, pct, spp); D.sc = P.sc; print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[5:]): f, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); im = P.draw(float(f), 1 / 150, eval(e), eval(g), float(v), lambda: D.blender(f'{out}{j}')); D.save(im, f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
