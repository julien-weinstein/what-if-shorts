"""Inside the Garden (long-form #18): bowl full of people, stage, and what the sound does to them.   blender-env python gpu/lzhall.py SHOT OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' ..
Metres, stage in the middle, audience towards -y. SHOT: normal (130 dB) | crowd (180 dB: the front rows are knocked over, beat after beat) | dead (stage alone on a bare Earth, black sky)
People: 1.75 m tall, falling like an upright rod that gets a push p(r) x area x time; the sound loses pressure with distance (1/r)."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, bpy, oxsets as OS, lzview as LV; from mathutils import Vector; from bkit import *; from models import M_, bx; BEAT = 60 / 84; BEATS = 30
def fall(r, P0, n=60 * 24, seed=5):      # angle (rad, 0 = upright) of every person in time, 60 steps a second; P0 = pressure at 10 m in Pa
    q = np.random.default_rng(seed); m = len(r); a = q.normal(0, .02, m); w = np.zeros(m); lim = q.uniform(1.25, 1.5, m); I = 70 * 1.75 ** 2 / 3; o = []; tau = .030 * q.uniform(.7, 1.3, m); up = q.uniform(.0, 1., m)
    for k in range(n):
        t = k / 60; ph = t - r / 343; b = np.floor(ph / BEAT); hit = (ph > 0) & (np.floor((ph - 1 / 60) / BEAT) < b); w += hit * P0 * 10 / np.maximum(r, 10) * .6 * .95 * tau / I * np.cos(a)      # push on 0.6 m2 at chest height
        dz = np.where(k / 60 > r / 343 + .1, .22, 1.); bal = np.where(np.abs(a) < .28, (-a * 26 - w * 7) * dz, 0.); w += (9.81 * 1.5 / 1.75 * np.sin(a) + bal) / 60; a = a + w / 60; w = np.where(a > lim, 0, w); a = np.minimum(a, lim); o.append(a.copy())
    return np.array(o, 'f4')
def crowd_places(seed=3):      # floor in front of the stage and the tiers of the bowl
    r = np.random.default_rng(seed); P = []
    for y in np.arange(-15, -34, -1.0): [P.append((x + r.uniform(-.15, .15), y + r.uniform(-.18, .18), 0.)) for x in np.arange(-24, 24.1, .74)]
    for j in range(26):
        R = 36 + j * .95; n = int(2 * math.pi * R / .82)
        for i in range(n):
            a = 2 * math.pi * (i + r.uniform(-.15, .15)) / n
            if abs(math.remainder(a - math.pi / 2, 2 * math.pi)) < .42 or i % 23 == 0: continue
            P.append((R * math.cos(a), R * math.sin(a), 1.2 + j * .78))
    return np.array(P)
class Hall:
    def __init__(S, shot, pct, spp):
        from bview import start; S.shot = shot; S.sc, S.co = start(pct, spp); S.sc.render.resolution_x, S.sc.render.resolution_y = 1920, 1080; S.sc.render.motion_blur_shutter = .5; S.co.data.clip_start = .05; S.co.data.clip_end = 30000
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT': bpy.data.objects.remove(o)
        w = bpy.data.worlds.new('w'); S.sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.05, .07, .16, 1); b.inputs[1].default_value = .16 if shot != 'dead' else 0.
        S.g, S.lamp = LV.stage((0, 0, 0), s=1.); S.sp = []
        for i, x in enumerate(np.linspace(-20, 20, 9)): S.sp.append((S.spot((x, -9.3, 18.6), (x * .55, 2 + (i % 2) * 2.5, 4.), ((1, .22, .07), (1, .66, .26), (.30, .25, 1))[i % 3], 42000, 34), i % 3))
        for i, x in enumerate((-19, -12.5, -6, 6, 12.5, 19)): S.sp.append((S.spot((x, 8.2 if abs(x) < 10 else 6., 18.9), (x * 1.5, -34, 4 + 6 * (i % 2)), ((.25, .40, 1), (1, .28, .10), (1, .75, .35))[i % 3], 60000, 15), i % 3))      # from behind, over the heads of the audience
        if shot == 'dead': return S.bare()
        conc, seat, dark = M_('conc', (.20, .18, .17), .85), M_('seat', (.20, .05, .05), .7), M_('wall', (.07, .065, .07), .9)
        for j in range(26):
            R = 35.6 + j * .95; z = 1.2 + j * .78; n = 120; a = np.linspace(0, 2 * math.pi, n, endpoint=False); ring = lambda q, h: np.c_[q * np.cos(a), q * np.sin(a), np.full(n, h)]; V = np.concatenate([ring(R, z - .78), ring(R, z), ring(R + .95, z)]); i = np.arange(n); k = (i + 1) % n; mesh(f't{j}', V, np.concatenate([np.c_[i, k, k + n, i + n], np.c_[i + n, k + n, k + 2 * n, i + 2 * n]]), conc if j % 9 else seat)
        lathe('shell', [(61, 20), (64, 21), (64, 40), (40, 43), (0, 44.5)], dark, 96); bx('floor', (0, 0, -.05), (80, 80, .1), M_('fl', (.09, .08, .075), .6)); bx('bar', (0, -13.4, .6), (48, .12, 1.1), M_('barr', (.45, .46, .48), .35, metal=.9))
        n = 40; C_, S_ = [], []
        for k in range(n): x = -60 + 120 * k / (n - 1); l = 2 * math.sqrt(max(1, 62 ** 2 - x * x)); C_.append((x, 0, 40.5)); S_.append((.35, l, .9))
        boxes('beams', np.array(C_), np.array(S_), M_('beam', (.16, .16, .17), .5, metal=.6)); [S.spot((70 * math.cos(a) * .6, 70 * math.sin(a) * .6, 37.5), (20 * math.cos(a), 20 * math.sin(a) - 8, 2), (.42, .50, 1.), 90000, 66) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + .4]
        S.haze(); S.P = crowd_places(); S.r = np.hypot(S.P[:, 0], S.P[:, 1]); q = np.random.default_rng(8); S.k = q.integers(0, 12, len(S.P)); S.ph = q.uniform(-.06, .06, len(S.P)); S.h = q.uniform(.92, 1.08, len(S.P)); S.yaw = np.arctan2(S.P[:, 0], -S.P[:, 1]) + q.normal(0, .15, len(S.P)); c = bpy.data.collections.new('ppl')      # they face the middle
        cols = [(.45, .07, .05), (.08, .13, .32), (.55, .48, .36), (.10, .10, .11), (.30, .18, .08), (.10, .25, .16), (.62, .60, .58), (.35, .10, .25), (.50, .33, .08), (.14, .20, .24), (.24, .05, .05), (.40, .38, .42)]
        for i, col in enumerate(cols):
            m = mat(f'p{i}', (1, 1, 1), .75)[0]; t = m.node_tree; bs = t.nodes['Principled BSDF']; z = nd(t, 'ShaderNodeTexCoord'); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(z.outputs['Object'], x.inputs[0]); rp = nd(t, 'ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; e = rp.color_ramp.elements; e[0].position, e[0].color = 0., (.05, .07, .14, 1); e[1].position, e[1].color = .50, (*col, 1); u = e.new(.80); u.color = (.50, .33, .23, 1); u = e.new(.865); u.color = ((.06, .035, .02, 1), (.16, .09, .035, 1), (.02, .016, .014, 1))[i % 3]; t.links.new(nd_mul(t, x.outputs[2], .5 / 1.0), rp.inputs[0]); t.links.new(rp.outputs[0], bs.inputs['Base Color'])
            ears = shot == 'crowd'; o = person(f'pp{i}', m, arm=((168, 168) if ears else ((165, 155), (30, 160), (25, 25), (150, 60))[i % 4]), leg=6); [cc.objects.unlink(o) for cc in list(o.users_collection)]; c.objects.link(o)
        S.ins = instancer('people', c); S.A = fall(S.r, 20000. if shot == 'crowd' else 0.) if shot == 'crowd' else None
    def spot(S, p, g, col, e, ang):
        d = bpy.data.lights.new('s', 'SPOT'); d.energy = e; d.color = col; d.spot_size = math.radians(ang); d.spot_blend = .35; d.shadow_soft_size = .3; o = link(bpy.data.objects.new('s', d)); o.location = p; o.rotation_euler = (Vector(g) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); d['e'] = e; return d
    def haze(S):      # stage smoke: the lamps draw beams in it
        o = bx('air', (0, 0, 21), (126, 126, 42), M_('tmp', (1, 1, 1)), 0); m = bpy.data.materials.new('haze'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = .0014; v.inputs['Anisotropy'].default_value = .35; u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(v.outputs[0], u.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m)
    def bare(S):      # a crater floor without air: sharp sun, black sky
        import rsets; n = 300; x = np.linspace(-1, 1, n); x = np.sign(x) * (np.abs(x) ** 2.6) * 9000; X, Y = np.meshgrid(x, x); r = np.hypot(X, Y); q = np.random.default_rng(3); Z = np.zeros((n, n))
        for L_, a in ((1500, 60), (420, 20), (110, 5), (32, 1.4), (9, .35)):
            for _ in range(5): k = q.normal(0, 1, 2); k = k / np.linalg.norm(k) * 2 * math.pi / L_ * q.uniform(.7, 1.5); Z += a / 2.2 * np.sin(k[0] * X + k[1] * Y + q.uniform(0, 6.28))
        Z = Z * np.clip((r - 60) / 500, 0, 1) - r * r / 2 / 6.371e6 * 8 + np.clip((r - 3500) / 3000, 0, 1) ** 2 * 650 - .1; i = np.arange(n * n).reshape(n, n); m, t, b = mat('rock', (.20, .17, .145), .95); t.links.new(ramp(t, noise(t, .05, 12, .62), [(.3, (.10, .085, .075)), (.7, (.27, .23, .19))]), b.inputs['Base Color']); bump(t, b, noise(t, .9, 10, .65), .9, .5); mesh('gr', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, True)
        R = []
        for _ in range(900): a, d = q.uniform(0, 6.28), 27 + q.exponential(90); s = q.uniform(.15, .9) * (1 + d / 120); R.append((d * math.cos(a), d * math.sin(a), s))
        R = np.array(R); rk, t, b = mat('blk', (.20, .18, .165), .95); bump(t, b, noise(t, 1.2, 10, .65), .8, .4); v, f = ico(3); c = bpy.data.collections.new('rk')
        for k in range(6): w = v * (1 + .30 * np.sin(v @ q.normal(0, 2.2, 3) + q.uniform(0, 6))[:, None] + .18 * np.sin(v @ q.normal(0, 5, 3))[:, None]) * q.uniform(.55, 1, 3); o = mesh(f'rk{k}', w, f, rk); [cc.objects.unlink(o) for cc in list(o.users_collection)]; c.objects.link(o)
        g = Z[np.searchsorted(x, R[:, 1]).clip(0, n - 1), np.searchsorted(x, R[:, 0]).clip(0, n - 1)]; pts(instancer('rocks', c), np.c_[R[:, :2], g + R[:, 2] * .2], q.uniform(0, 6.28, (len(R), 3)), R[:, 2], q.integers(0, 6, len(R)))
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = 4.2; d.angle = .009; d.color = (1, .96, .90); o = link(bpy.data.objects.new('sun', d)); o.rotation_euler = (math.radians(66), 0, math.radians(-38)); w = S.sc.world.node_tree; nz = nd(w, 'ShaderNodeTexVoronoi'); nz.inputs['Scale'].default_value = 190.; tc = nd(w, 'ShaderNodeTexCoord'); w.links.new(tc.outputs['Generated'], nz.inputs['Vector']); rp = ramp(w, nz.outputs['Distance'], [(.0, (1., 1., 1.)), (.055, (0., 0., 0.))]); bg = w.nodes['Background']; w.links.new(rp, bg.inputs[0]); bg.inputs[1].default_value = .8
    def draw(S, t, dt, e, g, fov, out, **k):
        b = math.exp(-(max(0, t) % BEAT) / .25); n = int(max(0, t) / BEAT); S.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8 + 26 * b
        for d, c in S.sp: d.energy = d['e'] * (.45 + 1.0 * b * (1. if (n + c) % 3 else .55))
        if S.shot != 'dead':
            jump = np.abs(np.sin(math.pi * (t / BEAT + S.ph))) ** 1.4 * .16; P = S.P.copy(); rot = np.c_[0 * S.yaw, 0 * S.yaw, -S.yaw]
            if S.A is None: P[:, 2] += jump * (S.k % 3 > 0); rot[:, 0] = .05 * np.sin(2 * math.pi * (t / BEAT / 2 + S.ph * 3))
            else: a = S.A[min(len(S.A) - 1, max(0, int(t * 60)))]; rot[:, 0] = a; P[:, 2] += .16 * np.clip(a, 0, 1)      # backwards, away from the stage
            pts(S.ins, P, rot, S.h, S.k)
        OS.look(S.co, e, g, fov); S.sc.frame_set(1); return OS.shoot(S.sc, out)[0]
def nd_mul(t, a, k): m = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); t.links.new(a, m.inputs[0]); m.inputs[1].default_value = k; return m.outputs[0]
if __name__ == '__main__':
    n, out, pct, spp, ex = sys.argv[1:6]; t0 = time.time(); S = Hall(n, int(pct), int(spp)); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[6:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); OS.save(S.draw(float(t), 1 / 30, eval(e), eval(g), float(v), out), float(ex), f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
