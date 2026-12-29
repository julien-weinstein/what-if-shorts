"""The indestructible family car: a smooth 4.4 m hatchback, x forward, z up, metres, wheels on z = 0.   python herocar.py OUT.jpg   draws it from four sides"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy, bmesh; from mathutils import Vector, Matrix
WX, WR, TW = (1.36, -1.30), .335, .78      # axle positions, wheel radius, half track
def ip(x, P): a = np.array(sorted(P), float); return np.interp(x, a[:, 0], a[:, 1])
def smooth(x, P, w=.10): return float(np.mean([ip(x + d, P) for d in np.linspace(-w, w, 9)]))
BELT = [(-2.2, .86), (-2.0, .98), (-1.0, .97), (.9, .93), (1.35, .90), (1.9, .80), (2.12, .70), (2.2, .62)]      # shoulder line
BOT = [(-2.2, .42), (-2.05, .30), (-1.7, .22), (1.8, .20), (2.08, .26), (2.2, .36)]
WID = [(-2.2, .66), (-2.08, .80), (-1.6, .875), (1.4, .885), (1.9, .83), (2.1, .72), (2.2, .58)]
def mats(red=(.62, .018, .014)):
    def M(n, c, r, me=0., coat=0., em=None):
        m = bpy.data.materials.new('hc_' + n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
        if em: b.inputs['Emission Color'].default_value = (*em[0], 1); b.inputs['Emission Strength'].default_value = em[1]
        return m
    return dict(paint=M('paint', red, .32, .15, 1.), glass=M('glass', (.012, .016, .02), .03, 0., 1.), dark=M('dark', (.018, .018, .02), .55), tyre=M('tyre', (.022, .021, .021), .82), rim=M('rim', (.62, .63, .65), .22, 1.), lamp=M('lamp', (.80, .84, .88), .08, .2, 1., ((1, .96, .88), 1.2)), tail=M('tail', (.20, .002, .004), .08, 0., 1., ((1, .01, .01), 2.2)), chrome=M('chrome', (.75, .76, .78), .12, 1.), plate=M('plate', (.85, .84, .78), .4))
def obj(name, V, F, mat, sub=0, smooth_=True, bevel=0., parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.validate(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); smooth_ and me.shade_smooth()
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 3; q.limit_method = 'ANGLE'; q.angle_limit = .6
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    if parent: o.parent = parent
    return o
def grid(P, close=False):      # faces of a grid of points (n x m)
    n, m = P.shape[:2]; I = np.arange(n * m).reshape(n, m); A = [(I[i, j], I[i + 1, j], I[i + 1, (j + 1) % m], I[i, (j + 1) % m]) for i in range(n - 1) for j in range(m if close else m - 1)]; return P.reshape(-1, 3), A
def body(M, root):
    xs = np.unique(np.r_[np.linspace(-2.2, 2.2, 89), [w + s * d for w in WX for s in (-1, 1) for d in (.40, .385, .3, .2, .1)]]); R = []
    for x in xs:
        b, t, w = smooth(x, BOT), smooth(x, BELT), smooth(x, WID, .12); arch = max([math.sqrt(max(0, .40 ** 2 - (x - a) ** 2)) for a in WX]); lo = max(b, WR + arch - .01 if arch > 0 else 0)
        flare = .022 * max(math.exp(-((x - a) / .42) ** 4) for a in WX); zz = np.linspace(0, 1, 9); z = lo + (t - lo) * zz; k = (z - b) / max(1e-3, t - b); y = w * (1 - .055 * (1 - k) ** 3 - .075 * k ** 5) + flare * np.clip(1.2 - k, 0, 1) + .010 * np.exp(-((k - .72) / .045) ** 2)
        side = np.c_[np.full(9, x), y, z]; crown = [(x, w * .925 * q, t + (.045 if x > .9 or x < -1.6 else .02) * (1 - q ** 2)) for q in (.88, .6, .3)]; R.append(np.r_[side, crown, [(x, 0, t + (.045 if x > .9 or x < -1.6 else .02))]])
    R = np.array(R); L = R[:, ::-1][:, 1:] * [1, -1, 1]; V, F = grid(np.concatenate([R, L], 1)); n, m = len(R), R.shape[1] * 2 - 1; F = F + [tuple(range(m)), tuple((n - 1) * m + np.arange(m))]; o = obj('body', V, F, M['paint'], 1, True, 0, root); o.modifiers.new('so', 'SOLIDIFY').thickness = .02
    f = np.array([[x, s * (smooth(x, WID) - .10), z] for x in np.linspace(-2.1, 2.1, 30) for s, z in ((-1, .27), (1, .27))]).reshape(30, 2, 3); obj('floor', *grid(f), M['dark'], 0, True, 0, root)
    for a in WX:      # dark wheel wells
        for s in (-1, 1): th = np.linspace(-.1, math.pi + .1, 20); obj('well', *grid(np.array([[[a + .405 * math.cos(q), s * y, WR + .405 * math.sin(q)] for y in (.50, .86)] for q in th])), M['dark'], 0, True, 0, root); obj('wellb', [(a + .4 * math.cos(q), s * .52, WR + .4 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)], [tuple(range(24))], M['dark'], 0, False, 0, root)
ROOF = [(1.12, .93), (.95, .99), (.30, 1.39), (.0, 1.455), (-.6, 1.475), (-1.3, 1.43), (-1.62, 1.37), (-1.98, 1.02), (-2.06, .95)]      # windscreen, roof, tailgate
def cabin(M, root):
    xs = np.linspace(-2.06, 1.12, 60); R = []
    for x in xs:
        t = smooth(x, ROOF, .05); b = smooth(x, BELT) - .02; w0 = smooth(x, WID) * .915; h = max(.004, t - b); k = np.linspace(0, 1, 8); w1 = w0 - .235 * h / .5; r = min(.11, h * .4); y = w0 + (w1 - w0) * k; z = b + h * k; y[-1] -= r * .9; y[-2] -= r * .12; z[-2] = b + h - r * .55; R.append(np.r_[np.c_[np.full(8, x), y, z], [(x, y[-1] * q, t + .012 * (1 - q * q)) for q in (.66, .33, 0)]])
    R = np.array(R); obj('cabin', *grid(np.concatenate([R, (R[:, ::-1] * [1, -1, 1])[:, 1:]], 1)), M['glass'], 1, True, 0, root)
    def strip(P, wd, out, name='pil', mat='paint', th=.02):      # painted band lying on the glass along points P
        P = np.array(P, float)
        for s in (-1, 1): Q = P * [1, s, 1]; W = np.array(wd) * [1, s, 1]; N = np.array(out) * [1, s, 1]; o = obj(name, *grid(np.stack([Q - W / 2 + N, Q + W / 2 + N], 1)), M[mat], 0, True, 0, root); q = o.modifiers.new('so', 'SOLIDIFY'); q.thickness = th; q.offset = 0; q = o.modifiers.new('b', 'BEVEL'); q.width = .006; q.segments = 2
    def on(x, k):      # point on the side of the cabin: x and height share k
        i = np.argmin(abs(xs - x)); return R[i, int(round(k * 7))]
    P0 = np.array([[R[i, -1 - j] for j in range(4)] for i in range(len(xs)) if -1.60 < xs[i] < .26]); Pm = np.concatenate([P0[:, ::-1], (P0 * [1, -1, 1])[:, 1:]], 1) + [0, 0, .008]; o = obj('roof', *grid(Pm), M['paint'], 1, True, 0, root); q = o.modifiers.new('so', 'SOLIDIFY'); q.thickness = .02
    edge = [R[i, 6] for i in range(len(xs))]; strip([e + [0, .004, .0] for e, x in zip(edge, xs) if -1.70 < x < 1.10], (0, .035, .045), (0, .0, .006))      # A pillar, roof rail, C pillar in one sweep
    for x, wd in ((-.33, .075), (-1.18, .05)): strip([on(x - .06 * k, k) for k in np.linspace(0, .9, 7)], (wd, 0, 0), (0, .006, .0), 'pil', 'dark' if x > -1 else 'paint')
    strip([on(x, k) for x, k in zip(np.linspace(-1.84, -1.50, 8), np.linspace(.0, .80, 8))], (.17, 0, 0), (0, .004, 0)); strip([[x, smooth(x, WID) * .925, smooth(x, BELT) + .008] for x in np.linspace(-1.7, .95, 30)], (0, .012, .022), (0, .004, 0), 'trim', 'chrome')
def box(M, root, c, s, mat, bev=.02, rot=(0, 0, 0), name='bx'):
    v = np.array([[a, b, d] for a in (-.5, .5) for b in (-.5, .5) for d in (-.5, .5)]) * s; o = obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], M[mat], 0, True, bev, root); o.location = c; o.rotation_euler = rot; return o
def patch(M, root, x0, x1, z0, z1, mat, front, y0, y1, out=.008, n=10, name='lamp'):      # a piece of the skin at the nose or tail in another material, y0..y1 measured as a share of the width
    for s in (-1, 1):
        P = []
        for i in range(n):
            q = y0 + (y1 - y0) * i / (n - 1); row = []
            for z in np.linspace(z0, z1, 5): X = (2.2 if front else -2.2); w = lambda x: smooth(x, WID, .12); g = np.linspace(1.2, 2.2, 160) * (1 if front else -1); ok = [x for x in g if w(x) * .955 >= min(q * .86, .82)]; X = max(ok) if front else min(ok); row.append((X + (out if front else -out), s * (q * .86 + out * .5), z - .05 * (abs(X) < 2.0) * 0))
            P.append(row)
        o = obj(name, *grid(np.array(P)), M[mat], 1, True, 0, root); q = o.modifiers.new('so', 'SOLIDIFY'); q.thickness = .03
def wheel(M, root, x, s):
    piv = bpy.data.objects.new('wheel', None); bpy.context.scene.collection.objects.link(piv); piv.parent = root; piv.location = (x, s * TW, WR); a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    prof = [(.205, -.09), (.30, -.105), (.328, -.095), (.335, -.06), (.335, .06), (.328, .095), (.30, .105), (.205, .09)]; P = np.array([[(r * math.cos(q), y, r * math.sin(q)) for r, y in prof] for q in np.r_[a, a[:1]]]); obj('tyre', *grid(P), M['tyre'], 0, True, 0, piv)
    for k in range(40): q = k / 40 * 2 * math.pi; b = box(M, piv, (.334 * math.cos(q), 0, .334 * math.sin(q)), (.012, .17, .022), 'tyre', 0, (0, -q, .25 * (-1) ** k), 'tread')
    prof = [(.215, .10), (.222, .085), (.205, .07), (.20, -.08)]; P = np.array([[(r * math.cos(q), s * y, r * math.sin(q)) for r, y in prof] for q in np.r_[a, a[:1]]]); obj('rim', *grid(P), M['rim'], 0, True, 0, piv); obj('disc', [(.2 * math.cos(q), s * .02, .2 * math.sin(q)) for q in a], [tuple(range(48))], M['dark'], 0, False, 0, piv)
    for k in range(10): q = k / 5 * math.pi; box(M, piv, (.115 * math.cos(q), s * .072, .115 * math.sin(q)), (.19, .028, .030), 'rim', .008, (0, -q, 0), 'spoke')
    o = obj('hub', [(.045 * math.cos(q), s * .092, .045 * math.sin(q)) for q in a], [tuple(range(48))], M['chrome'], 0, False, 0, piv); return piv
def car(red=(.62, .018, .014)):      # returns the root (empty) and the four wheels; turn a wheel with rotation_euler.y
    M = mats(red); root = bpy.data.objects.new('car', None); bpy.context.scene.collection.objects.link(root); body(M, root); cabin(M, root)
    patch(M, root, 0, 0, .60, .70, 'lamp', True, .56, .98); patch(M, root, 0, 0, .66, .84, 'tail', False, .50, .95, .02); patch(M, root, 0, 0, .34, .50, 'dark', True, .0, .62, .006, name='grille'); patch(M, root, 0, 0, .60, .655, 'dark', True, .0, .50, .005, name='grille'); patch(M, root, 0, 0, .36, .48, 'dark', False, .0, .70, .005, name='bumper')
    box(M, root, (2.232, 0, .45), (.02, .50, .11), 'plate', .006); box(M, root, (-2.232, 0, .60), (.02, .50, .11), 'plate', .006); box(M, root, (2.225, 0, .628), (.02, .12, .06), 'chrome', .012)
    for s in (-1, 1): box(M, root, (.83, s * .985, 1.0), (.12, .19, .13), 'paint', .04, (0, 0, s * .1), 'mirror'); box(M, root, (.86, s * .89, .955), (.06, .10, .03), 'dark', .01); [box(M, root, (x, s * (smooth(x, WID) + .004), .80), (.17, .03, .028), 'chrome', .01) for x in (-.18, -1.02)]; [box(M, root, (x, s * (smooth(x, WID) * .965), .60), (.005, .03, .60), 'dark', 0) for x in (.80, -.36)]; box(M, root, (.02, s * .85, .235), (1.85, .06, .07), 'dark', .02, name='sill')
    return root, [wheel(M, root, x, s) for x in WX for s in (-1, 1)]
if __name__ == '__main__':
    from bkit import *; from bview import flat, solid2; bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(40, 24, bounces=6, blur=0); sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sky(32, 300, .12); flat('road', solid2('rd', (.07, .07, .073), 2.), -400, -400, 400, 400, 0.); root, W = car()
    I = []
    for k, (e, g) in enumerate([((5.2, -4.2, 1.5), (.2, 0, .65)), ((0, -7.2, 1.2), (0, 0, .7)), ((-5.2, -4.0, 1.9), (-.2, 0, .65)), ((6.0, .4, 1.0), (0, 0, .7))]):
        d = Vector(g) - Vector(e); co.location = e; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(44); sc.render.filepath = f'/tmp/hc{k}.jpg'; bpy.ops.render.render(write_still=True); I.append(f'/tmp/hc{k}.jpg')
    import subprocess; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *sum([['-i', i] for i in I], []), '-filter_complex', '[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack', sys.argv[1]])
