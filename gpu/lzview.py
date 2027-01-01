"""Midtown round the Garden for long-form #18.   blender-env python gpu/lzview.py RUN OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' ..      RUN = roof | city (out/lz/c_RUN)
Metres, x east, y north, measured from the middle of the Garden; t = seconds of music in that run. Blender draws the wreckage, the stage and its light; fire, dust and the fronts are added with the depth picture."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, bpy, oxlook as O, oxsets as OS, nbview as NV, nbmap as NM, t2cview as C, oxout as OX; from bkit import *; from models import M_, bx; from tween import between; U = .02; BEAT = 60 / 84
def stage(at, s=U, k=1.):      # a wall of amplifiers, a truss with lamps, a drum kit and four figures without faces; returns the lamps that beat with the music
    g = bpy.data.objects.new('stage', None); link(g); blk, grl, fr, wd = M_('ampb', (.022, .021, .020), .55), M_('grille', (.10, .085, .065), .9), M_('truss', (.35, .36, .38), .35, metal=.9), M_('deck', (.10, .07, .05), .6); hot_ = mat('lamp', (1, .8, .5), .4, emit=6.)[0]; o = []
    o.append(bx('deck', (0, 0, 1.), (44, 22, 2.), wd, .05)); r = np.random.default_rng(4)
    C_, S_, G_, H2 = [], [], [], []
    for lay, (y, nz) in enumerate(((7.5, 9), (4.9, 5))):
        for i in range(-9, 10):
            if lay and abs(i) < 5: continue
            for j in range(nz): c = (i * 2.1 + r.uniform(-.03, .03), y + r.uniform(-.05, .05), 2 + .8 + j * 1.62); C_.append(c); S_.append((2.0, 1.5, 1.55)); G_.append((c[0], c[1] - .76, c[2] - .1)); H2.append((1.8, .03, 1.2))
    o += [boxes('amps', np.array(C_), np.array(S_), blk), boxes('gr', np.array(G_), np.array(H2), grl)]; cm, rm_ = M_('cone', (.030, .028, .026), .55), M_('ring', (.42, .40, .36), .3, metal=.9); a_ = np.linspace(0, 2 * np.pi, 20, endpoint=False); ca = np.c_[np.cos(a_), 0 * a_, np.sin(a_)]; i_ = np.arange(20); k2 = (i_ + 1) % 20
    for nm, prof, m in (('cn', ((.04, .05), (.13, .045), (.25, .0)), cm), ('rg', ((.25, -.012), (.285, -.012)), rm_)): CC = np.array([(g_[0] + sx * .45, g_[1] - .022, g_[2] + sz * .29) for g_ in G_ for sx in (-1, 1) for sz in (-1, 1)]); V = np.concatenate([ca * R0 + [0, dy, 0] for R0, dy in prof]); F_ = np.concatenate([np.c_[i_ + 20 * q, k2 + 20 * q, k2 + 20 * (q + 1), i_ + 20 * (q + 1)] for q in range(len(prof) - 1)]); o.append(mesh(nm, (CC[:, None] + V[None]).reshape(-1, 3), (F_[None] + len(V) * np.arange(len(CC))[:, None, None]).reshape(-1, 4), m, True))
    T = [((x, y, 11.), (.45, .45, 18.)) for x in (-21, 21) for y in (-9, 9)] + [((0, y, 20.), (43, .5, .7)) for y in (-9, 9)] + [((x, 0, 20.), (.5, 18, .7)) for x in (-21, 21)]; o.append(boxes('tr', np.array([t[0] for t in T], float), np.array([t[1] for t in T]), fr)); L = [(x, -9.1, 19.5) for x in np.linspace(-20, 20, 13)]; o.append(boxes('lm', np.array(L), np.full((13, 3), (.9, .5, .9)), hot_))
    gd = M_('brass', (.9, .62, .18), .25, metal=1.); rd = M_('shell', (.55, .30, .06), .25, coat=.8); sk = M_('head', (.80, .76, .68), .5); ch = M_('chrome', (.7, .7, .72), .2, metal=1.); dw = M_('dwood', (.10, .05, .025), .35, coat=.5); Z0 = 2.; h_ = 1.85 * 1.35
    def dressed(n, shirt, pants, hair):      # clothes by height; long hair, no face
        m = mat(n, (1, 1, 1), .7)[0]; t = m.node_tree; x = nd(t, 'ShaderNodeSeparateXYZ'); tc = nd(t, 'ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'], x.inputs[0]); mr = nd(t, 'ShaderNodeMath', operation='DIVIDE'); t.links.new(x.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = h_; rp = nd(t, 'ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; e = rp.color_ramp.elements; e[0].position, e[0].color = 0., (*pants, 1); e[1].position, e[1].color = .535, (*shirt, 1); u = e.new(.835); u.color = (.55, .36, .25, 1); t.links.new(mr.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color']); return m, M_(n + 'h', hair, .8)
    def rod(nm, p, q, r, m): p, q = np.array(p, float), np.array(q, float); d = q - p; l = np.linalg.norm(d); d /= l; u = np.cross(d, [.3, .2, 1]); u /= np.linalg.norm(u); w = np.cross(d, u); a = np.linspace(0, 2 * np.pi, 12, endpoint=False); V = np.concatenate([c + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) for c in (p, q)]); i = np.arange(12); k = (i + 1) % 12; return mesh(nm, V, np.c_[i, k, k + 12, i + 12], m, True)
    W_ = [dressed('guitar', (.06, .05, .07), (.05, .05, .06), (.03, .02, .015)), dressed('singer', (.35, .12, .30), (.12, .20, .42), (.62, .42, .14)), dressed('bass', (.50, .44, .30), (.20, .10, .05), (.16, .08, .03)), dressed('drums', (.75, .72, .66), (.07, .07, .08), (.10, .055, .025))]
    for q, (x, y, arm) in enumerate(((-9, -4.5, (42, 66)), (0, -7.2, (152, 38)), (9, -4.5, (66, 42)), (0, 3.2, (96, 96)))):
        z = Z0 + (.9 if q == 3 else 0); f = person(f'm{q}', W_[q][0], (0, 0, 0), 180., arm, 16, h_); f.location = (x, y, z); o.append(f); hv, hf = ico(3); hv = hv * np.array([.23, .23, .30]) + [0, .07, 0]; hv[:, 2] -= np.where(hv[:, 2] < 0, .22, 0) * (hv[:, 1] > .0); w = mesh(f'hr{q}', hv, hf, W_[q][1], True); w.location = (x, y, z + h_ * .945); o.append(w)
        if q in (0, 2):      # a guitar: two bouts, neck, head
            sg = -1 if q == 0 else 1; c = np.array([x + .12 * sg, y - .40, z + h_ * .56]); d = np.array([-sg * .93, 0, .37]); n_ = np.array([.37 * sg, 0, .93])
            for a_, R_2, m in ((-.20, .31, rd), (.16, .24, rd)): v, fa = ico(4); o.append(mesh('gb', v * [R_2, .065, R_2] + c + d * a_, fa, m, True))
            o += [rod('nk', c + d * .3, c + d * 1.35, .045, dw), rod('hd', c + d * 1.33, c + d * 1.58, .085, dw), rod('pk', c - n_ * .12 + [0, -.07, 0], c + n_ * .12 + [0, -.07, 0], .035, ch)]
    o += [rod('mic', (0.25, -7.9, Z0), (.10, -7.75, Z0 + h_ * .86), .025, ch), rod('mich', (.10, -7.75, Z0 + h_ * .86), (.02, -7.62, Z0 + h_ * .90), .06, dw)]
    def drum(x, y, z, R, d, flat): v = lathe('dr', [(0, -d / 2), (R, -d / 2), (R, d / 2)], rd, 40, (0, 0, 0)); u = lathe('drh', [(0, d / 2 + .004), (R * .97, d / 2 + .004)], sk, 40, (0, 0, 0)); w = lathe('dri', [(R * 1.02, d / 2 - .05), (R * 1.03, d / 2 + .02), (R * .97, d / 2 + .02)], ch, 40, (0, 0, 0)); [setattr(k_, 'rotation_euler', (math.pi / 2, 0, 0) if flat else (.25, 0, 0)) or setattr(k_, 'location', (x, y, z)) for k_ in (v, u, w)]; o.extend((v, u, w))
    o.append(bx('riser', (0, 2.4, Z0 + .45), (8, 5, .9), blk, .04)); zb = Z0 + .9; drum(0, .9, zb + .72, .70, .8, True); [drum(*k_, False) for k_ in ((-.75, 1.1, zb + 1.55, .36, .4), (.0, 1.15, zb + 1.72, .33, .36), (.8, 1.1, zb + 1.55, .36, .4), (-1.75, 1.7, zb + .75, .48, .9), (1.8, 1.7, zb + .75, .48, .9))]
    for x, y, z in ((-2.5, 1.5, 2.35), (2.5, 1.5, 2.45), (-1.5, .9, 2.55), (1.6, .9, 2.6)): c_ = lathe('cy', [(0, .07), (.62, 0), (.62, -.012), (0, .05)], gd, 40, (0, 0, 0)); c_.location = (x, y, zb + z); c_.rotation_euler = (.28, 0, 0); o += [c_, rod('st', (x, y + .05, zb), (x, y, zb + z), .02, ch)]
    gong = lathe('gong', [(0, .03), (1.05, .03), (1.05, -.03), (0, -.03)], gd, 64, (0, 0, 0)); gong.location = (0, 4.6, zb + 2.3); gong.rotation_euler = (math.pi / 2, 0, 0); o.append(gong)
    for q in o: q.parent = g
    g.scale = (s * k,) * 3; g.location = [a * s for a in at]; return g, hot_
def shells(L, z, e, g, fov, c, F, sd, ex=1.):      # the fronts: thin shells of squeezed air, seen where the eye looks along them; F = [(radius, strength)]
    H, W = L.shape[:2]; E, R, ln = O.rays(e, g, fov, W, H); R = R.reshape(-1, 3).astype('f8'); D = (z * ln).reshape(-1); q = np.array(E) - np.array(c); B = R @ q; qq = q @ q; out = np.zeros(len(R)); dk = np.zeros(len(R)); hz = np.zeros(len(R))
    for r, s in F:
        if s < .004 or r < 3: continue
        w = max(2.2, .018 * r); d2 = B * B - qq + r * r; ok = d2 > 0; sq = np.sqrt(np.maximum(d2, 0)); d3 = np.maximum(0, B * B - qq + max(0., r - w) ** 2); s3 = np.sqrt(d3)
        for t0, t1 in ((-B - sq, -B - s3), (-B + s3, -B + sq)): hit = ok & (t1 > 0) & (t0 < D); up = E[2] + R[:, 2] * np.maximum(t0, 0) > -2; l = np.where(hit & up, np.minimum(t1, D) - np.maximum(t0, 0), 0.); out += s * (1 - np.exp(-np.maximum(l, 0) / (3.6 * w)))
        Pz = E + R * D[:, None]; rr = np.hypot(Pz[:, 0] - c[0], Pz[:, 1] - c[1]); hz += s * np.exp(-((rr - r) / (.9 * w)) ** 2) * (D < 1e5)      # where it touches streets and walls
    a = np.clip(.85 * out + .5 * hz, 0, .85).reshape(H, W, 1); return L * (1 - a) + a * np.float32([.86, .90, .96]) * ex
class Town(OX.Town):
    def __init__(S, run):
        C.MAP = R_ + 'out/nb/map/'; w = C.photo; C.photo = lambda m, half=C.HW, name='ground', **k: w(m, half, name, **k) if not (name == 'far' and m != 'nycw') else w('nycw', 30000., 'far', z=-3.); C.City.__init__(S, 'nyc', '../lz/c_' + run); C.photo = w; z = S.c; S.cen = z['c']; S.kill = 0
        d = S.t[:, :2] - S.cen; r = np.linalg.norm(d, axis=1); k = r > 75; S.t, S.th, S.rot, S.tfall, S.tmax, S.tk = [q[k] for q in (S.t, S.th, S.rot, S.tfall, S.tmax, S.tk)]; d, r = d[k], r[k]; rg = (np.arange(z['PK'].shape[1]) + .5) * 2.; A = np.stack([np.interp(r, rg, p) for p in z['PK']]); B_ = np.stack([np.interp(r, rg, t) + i * BEAT for i, t in enumerate(z['TK'])]); b = np.argmax(A > 17, 0); b[~(A > 17).any(0)] = 0; n = np.arange(len(r)); S.tarr, S.tp, S.tr, S.td = B_[b, n], A[b, n], r, (d / np.maximum(r, 1)[:, None]).T
    def fronts(S, t):      # radius and strength of every front on its way
        z = S.c; rg = (np.arange(z['TK'].shape[1]) + .5) * 2.; o = []
        for i, T in enumerate(z['TK']):
            s = t - i * BEAT
            if s > 0: r = float(np.interp(s, T, rg)); p = float(np.interp(r, rg, z['PK'][i])); r < 7900 and o.append((r, min(.75, .30 * (p / 20.) ** .45) * min(1., 1.6 - r / 5000)))
        return o
class Out:
    def __init__(S, run, pct, spp, sky=(13, 262, .10)):
        NM.use('nyc'); S.sc, S.co = C.begin(pct, spp); el, az, st = sky; NV.sky(el, 0, st, turb=2.2); C.haze(15000., (.70, .66, .64), .8); NV.Place.sun(S, el, az); S.town = Town(run); S.town.fog.put = lambda *a: None; S.g, S.lamp = stage((*S.town.cen, .2)); S.run = run; S.F = 'out/lz/core'; S.nf = len([q for q in os.listdir(S.F) if q[0].isdigit()]) if os.path.isdir(S.F) else 0
        S.t1 = next((i * BEAT for i, d in enumerate(S.town.c['DB']) if d >= 229), 1e9)      # when the air itself starts to glow
    def core(S, t):
        if not S.nf or t < S.t1: return None
        q = O.load(f"{S.F}/{min(S.nf - 1, int(round((t - S.t1) * 30))):04d}.npz"); q['lo'] = q['lo'] + np.array([*S.town.cen, 0.]); return q if min(q['T'].shape) >= 8 else None
    def draw(S, t, dt, e, g, fov, out, ex=1.):
        T = S.town; o_ = np.array([*T.cen, 0.]); e, g = np.array(e, float) + o_, np.array(g, float) + o_; T.eye = tuple(e); f = max(0, t) / T.ft; T.frame(f, max(.3, dt / T.ft)); C.look(S.co, e, g, fov); b = math.exp(-(t % BEAT) / .22); S.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5 + 40 * b
        q = S.core(t); k = .10; B = OS.blobs(q, k) if q is not None else []; OS.lamps([(p * U, R * U, w * U * U) for p, R, w in B]); S.sc.frame_set(1); L, z = OS.shoot(S.sc, out); H, W = L.shape[:2]; z = z / U
        den = T.x(f, 'den').astype('f4'); den = np.minimum(den, 40 * np.median(den[den > 1e-6]) if (den > 1e-6).any() else 1) * np.clip((1 - np.linspace(0, 1, den.shape[2])) / .45, 0, 1) ** 1.5; [np.multiply(den, np.clip(np.minimum(np.arange(n_), np.arange(n_)[::-1]) / 8, 0, 1).reshape([-1 if a_ == i_ else 1 for i_ in range(3)]), out=den, casting='unsafe') for a_, n_ in ((0, den.shape[0]), (1, den.shape[1]))]; den = den.astype('f4'); pw = float(sum(w[0] for _, _, w in B)); cen = np.average([b_[0] for b_ in B], axis=0, weights=[b_[2][0] for b_ in B]) if B else np.array([*T.cen, 5.]); du = (den, T.c['lo'], float(T.c["h"]), .030, (.42, .37, .31), pw * .25, (*cen, 120.))
        L = shells(L, z, e, g, fov, (*T.cen, 4.), T.fronts(t), S.sd, ex=.55)
        q = q or dict(T=np.full((8,) * 3, 290, 'f4'), so=np.zeros((8,) * 3, 'f4'), h=1., lo=np.array([0, 0, -900.]), d0=np.zeros((3, 4, 4, 4), 'f4'), d1=np.zeros((3, 4, 4, 4), 'f4'), wt=1., cyc=np.zeros(2)); F, a = O.view(q, e, g, fov, W, H, k, dep=np.minimum(z, 1e6), sund=S.sd, sun=(1.15, .85, .58), sky=(.24, .26, .32), alb=.16, L=230., cold=.8, gself=.22, dust=du); return L * (1 - a[..., None]) + F
if __name__ == '__main__':
    n, out, pct, spp, ex = sys.argv[1:6]; t0 = time.time(); S = Out(n, int(pct), int(spp)); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[6:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); OS.save(S.draw(float(t), 1 / 30, eval(e), eval(g), float(v), out), float(ex), f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
