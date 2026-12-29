"""Draw a strip.py run.   python gpu/stripview.py DIR OUT f0,f1.. PCT SPP ex,ey,ez:tx,ty,tz:FOV     (metres; the car runs along y at x = 0)"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
from landview import *
import landview as LV, cview as CV; from bview import solid2
class City:
    def __init__(S, L, el=34, rot=235):
        S.L = L; FT, _, W, h = np.load(L + '/city.npz')['meta']; S.R = W / 1.35; S.h = float(h); S.FT = float(FT); r = np.load(L + '/run.npz'); S.v, S.y0, S.E = float(r['kmh']) / 3.6, float(r['y0']), float(r['E']); sky(el, rot, .09, turb=1.4); flat('land', earth(), -20000, -20000, 20000, 20000, -.02); tr = streets(S.R); suburbs(S.R - 20, 14000., 48. if 'ball' in r.files and float(r['ball']) else 0.); S.R < 1500 and drop(tr); S.T = Place(L, True); S.fog = WV.Fog(bpy.context.scene, dust=(.44, .39, .33)); haze(900., (.56, .62, .70), .8); S.g = None; S.Rs = math.sqrt(S.E / 1.2) / 680; S.off = 'off' in r.files and float(r['off']) > 0; S.dk = {300000: .45, 20000: .3, 1000000: .8}.get(round(float(r['kmh'])), 1.5); S.dk = .32 if round(float(r['kmh'])) == 40000 else S.dk
        S.ball = float(r['ball']) if 'ball' in r.files else 0.; S.tt = np.cumsum(S.FT / r['slow']) if S.ball else None
        m = S.m = bpy.data.materials.new('glowline'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); S.e = nd(t, 'ShaderNodeEmission'); S.mx = nd(t, 'ShaderNodeMixShader'); t.links.new(nd(t, 'ShaderNodeBsdfTransparent').outputs[0], S.mx.inputs[1]); t.links.new(S.e.outputs[0], S.mx.inputs[2]); t.links.new(S.mx.outputs[0], o.inputs['Surface'])
    def wake(S, f):      # the ball itself, and the white-hot air behind it, which cools in about a fifth of a second
        import ballview as BV
        t = S.tt[f]; y = S.y0 + S.v * (t - getattr(S, 'back', 0) * S.tt[0]); [drop(o) for o in getattr(S, 'bl', [])]; S.bl = []
        # the furrow the ball ploughs: about 26 m wide with banks of thrown-up earth (1.4 t of TNT for every metre)
        ye = min(y - 6, -S.y0 + 4000); r0 = np.random.default_rng(1); ny = 1100; yy_ = np.linspace(S.y0 - 1500, -S.y0 + 4000, ny); yy_ = yy_[yy_ < ye]; pr = np.array([(-24, .02), (-17, 3.2), (-12.5, 4.4), (-9, 1.6), (-4, .35), (0, .25), (4, .35), (9, 1.6), (12.5, 4.4), (17, 3.2), (24, .02)]); jt = r0.normal(0, 1, (ny, 11, 2))
        if len(yy_) > 1 and S.back < 1:
            if not hasattr(S, 'fm'): S.fm = solid2('furrow', (.055, .040, .028), 14. * U)
            n_ = len(yy_); gr = np.clip((ye - yy_) / S.v / .25, 0, 1)[:, None] if S.v else 1.; G_ = np.stack([pr[None, :, 0] + jt[:n_, :, 0] * 1.4, np.repeat(yy_[:, None], 11, 1), np.maximum(.06, pr[None, :, 1] * (1 + .35 * jt[:n_, :, 1]) * gr + .06)], -1).reshape(-1, 3) * U; i_ = np.arange(n_ - 1)[:, None] * 11 + np.arange(10); i_ = i_.ravel(); o = mesh('furrow', G_, np.c_[i_, i_ + 1, i_ + 12, i_ + 11], S.fm, True); S.bl.append(o)
        if y < -S.y0 + 3000: o = BV.ball(U, .5); o.location = (0, y * U, S.ball * U); S.bl += [*o.children, o]
        n = 90; ys = y - S.ball * .85 - (np.linspace(0, 1, n) ** 2) * min(S.v * .9, y - 3 * S.y0); age = (y - ys) / S.v; q = .7 * np.exp(-age / .035) * (S.back < 1) * (ys < -S.y0 + 2500); rad = np.minimum(S.Rs * .13, S.ball * .9 + np.sqrt(np.sqrt(S.E / 1.2) * np.maximum(age, 0)) * .10); th = np.arange(20) * 2 * np.pi / 20; k = np.arange(20)
        P = np.stack([np.cos(th)[None] * rad[:, None], np.repeat(ys[:, None], 20, 1), np.maximum(S.ball + np.sin(th)[None] * rad[:, None], .3)], -1).reshape(-1, 3) * U; F = np.concatenate([np.c_[k + 20 * i, np.roll(k, -1) + 20 * i, np.roll(k, -1) + 20 * (i + 1), k + 20 * (i + 1)] for i in range(n - 1) if q[i] > .015] or [np.zeros((0, 4), int)])
        if len(F):
            if not hasattr(S, 'wm'):
                m = S.wm = bpy.data.materials.new('dustwake'); m.use_nodes = True; t_ = m.node_tree; t_.nodes.clear(); o = nd(t_, 'ShaderNodeOutputMaterial'); a = nd(t_, 'ShaderNodeAttribute', attribute_name='hot'); e = nd(t_, 'ShaderNodeEmission'); t_.links.new(ramp(t_, a.outputs['Fac'], [(0, (.7, .06, .004)), (.3, (1., .20, .02)), (.7, (1., .46, .10))]), e.inputs['Color']); w = nd(t_, 'ShaderNodeMath', operation='MULTIPLY'); w.inputs[1].default_value = 7.; t_.links.new(a.outputs['Fac'], w.inputs[0]); t_.links.new(w.outputs[0], e.inputs['Strength']); tr = nd(t_, 'ShaderNodeBsdfTransparent'); mx = nd(t_, 'ShaderNodeMixShader'); c = nd(t_, 'ShaderNodeMath', operation='MULTIPLY', use_clamp=True); c.inputs[1].default_value = 1.6; t_.links.new(a.outputs['Fac'], c.inputs[0]); t_.links.new(c.outputs[0], mx.inputs[0]); t_.links.new(tr.outputs[0], mx.inputs[1]); t_.links.new(e.outputs[0], mx.inputs[2]); t_.links.new(mx.outputs[0], o.inputs['Surface'])
            o = mesh('wake', P, F, S.wm, True); attr(o, 'hot', np.repeat(q, 20).astype('f4')); S.bl.append(o)
    def frame(S, f):
        z, z1 = np.load(f'{S.L}/{f:04d}.npz'), np.load(f'{S.L}/{f + 1:04d}.npz'); S.T.pose(z, z1, float(S.tt[f + 1] - S.tt[f]) if S.ball else S.FT); den = z['den'].astype('f4'); n = den.shape; S.fog.clear(); S.fog.put(dict(density=np.clip(den * S.dk / U, 0, 4.)), 'dust', S.h * U, np.array([-n[0] * S.h / 2, -n[1] * S.h / 2, 0]) * U)
        if S.ball: return S.wake(f)
        if S.g: drop(S.g); S.g = None
        t = (f + 1) * S.FT; a = S.y0 * 3; b = min(-S.y0 * 3, S.y0 + S.v * t); q = math.exp(-max(0, t - .1) / .22)      # white-hot air along the track: as wide as the front while it is hotter than about 3000 K, cooling in a fraction of a second
        if q > .02 and not S.off: r = S.Rs * .13 * (1 + .6 * (1 - q)); th = np.arange(24) * 2 * np.pi / 24; c = np.c_[np.cos(th) * r, np.abs(np.sin(th)) * r]; P = np.r_[np.c_[c[:, 0], np.full(24, a), c[:, 1]], np.c_[c[:, 0], np.full(24, b), c[:, 1]]] * U; k = np.arange(24); S.g = mesh('glow', P, np.c_[k, np.roll(k, -1), np.roll(k, -1) + 24, k + 24], S.m); S.e.inputs[0].default_value = (1., .55 + .4 * q, .25 + .7 * q, 1); S.e.inputs[1].default_value = 40 * q ** 2 + 1.; S.mx.inputs[0].default_value = min(1., (q - .02) / .4) ** 1.5      # fades away instead of turning into a black strip
if __name__ == '__main__':
    L, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); sc, co = LV.start(pct, spp); C = City(L)
    for f in span(fr):
        C.frame(f)
        for j, cam in enumerate(sys.argv[6:]): e, g, fv = cam.split(':'); aim(co, dict(eye=tuple(np.array(eval(e)) * U), tgt=tuple(np.array(eval(g)) * U), fov=float(fv)), f); co.data.clip_end = 2e5; sc.frame_set(f); sc.render.filepath = f'{os.path.abspath(out)}/{f:04d}_{j}.jpg'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('done', f, j, round(time.time() - t0), 's', flush=True)
