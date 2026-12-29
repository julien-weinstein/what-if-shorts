"""Draw a strip.py run.   python gpu/stripview.py DIR OUT f0,f1.. PCT SPP ex,ey,ez:tx,ty,tz:FOV     (metres; the car runs along y at x = 0)"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
from landview import *
import landview as LV, cview as CV
class City:
    def __init__(S, L, el=34, rot=235):
        S.L = L; FT, _, W, h = np.load(L + '/city.npz')['meta']; S.R = W / 1.35; S.h = float(h); S.FT = float(FT); r = np.load(L + '/run.npz'); S.v, S.y0, S.E = float(r['kmh']) / 3.6, float(r['y0']), float(r['E']); sky(el, rot, .09, turb=1.4); flat('land', earth(), -20000, -20000, 20000, 20000, -.02); tr = streets(S.R); suburbs(S.R - 20, 14000.); S.R < 1500 and drop(tr); S.T = Place(L, True); S.fog = WV.Fog(bpy.context.scene, dust=(.44, .39, .33)); haze(900., (.56, .62, .70), .8); S.g = None; S.Rs = math.sqrt(S.E / 1.2) / 680; S.off = 'off' in r.files and float(r['off']) > 0; S.dk = {300000: .45, 20000: .3, 1000000: .8}.get(round(float(r['kmh'])), 1.5)
        m = S.m = bpy.data.materials.new('glowline'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); S.e = nd(t, 'ShaderNodeEmission'); t.links.new(S.e.outputs[0], o.inputs['Surface'])
    def frame(S, f):
        z, z1 = np.load(f'{S.L}/{f:04d}.npz'), np.load(f'{S.L}/{f + 1:04d}.npz'); S.T.pose(z, z1, S.FT); den = z['den'].astype('f4'); n = den.shape; S.fog.clear(); S.fog.put(dict(density=np.clip(den * S.dk / U, 0, 4.)), 'dust', S.h * U, np.array([-n[0] * S.h / 2, -n[1] * S.h / 2, 0]) * U)
        if S.g: drop(S.g); S.g = None
        t = (f + 1) * S.FT; a = S.y0 * 3; b = min(-S.y0 * 3, S.y0 + S.v * t); q = math.exp(-max(0, t - .1) / .22)      # white-hot air along the track: as wide as the front while it is hotter than about 3000 K, cooling in a fraction of a second
        if q > .02 and not S.off: r = S.Rs * .13 * (1 + .6 * (1 - q)); th = np.arange(24) * 2 * np.pi / 24; c = np.c_[np.cos(th) * r, np.abs(np.sin(th)) * r]; P = np.r_[np.c_[c[:, 0], np.full(24, a), c[:, 1]], np.c_[c[:, 0], np.full(24, b), c[:, 1]]] * U; k = np.arange(24); S.g = mesh('glow', P, np.c_[k, np.roll(k, -1), np.roll(k, -1) + 24, k + 24], S.m); S.e.inputs[0].default_value = (1., .55 + .4 * q, .25 + .7 * q, 1); S.e.inputs[1].default_value = 40 * q ** 2
if __name__ == '__main__':
    L, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); sc, co = LV.start(pct, spp); C = City(L)
    for f in span(fr):
        C.frame(f)
        for j, cam in enumerate(sys.argv[6:]): e, g, fv = cam.split(':'); aim(co, dict(eye=tuple(np.array(eval(e)) * U), tgt=tuple(np.array(eval(g)) * U), fov=float(fv)), f); co.data.clip_end = 2e5; sc.frame_set(f); sc.render.filepath = f'{os.path.abspath(out)}/{f:04d}_{j}.jpg'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('done', f, j, round(time.time() - t0), 's', flush=True)
