# The burning storm from orbit (long-form #11).   python nspace.py OUT f0,f1|a-b PCT SPP
# Units: 100 km. The cloud shield of the storm: 170 km in radius, 11-15 km high (real supercell anvils spread 100-300 km), wound up by the vortex's own wind (faster inside than outside), lit from below by the fire at its middle.
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; from bview import start; from scipy.ndimage import gaussian_filter, map_coordinates; import worb, bview, cview as WV
RE = 63.71; NG = 520; HX = 2.35; LAT, LON = 38., -96.      # the middle of the United States
def noise2(n, seed, a=1.7): r = np.random.default_rng(seed); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n))); k[0, 0] = 1; z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** -a * (k > 2.5 / n)).real; return (z / z.std()).astype('f4')
class Space:
    def __init__(S):
        S.tile = [noise2(1024, 3 + i) for i in range(2)]; sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.
        S.o, _, _ = worb.globe(); up = Vector((math.cos(math.radians(LAT)) * math.cos(math.radians(LON)), math.cos(math.radians(LAT)) * math.sin(math.radians(LON)), math.sin(math.radians(LAT)))); q = up.rotation_difference(Vector((0, 0, 1))); S.o.rotation_mode = 'QUATERNION'; S.o.rotation_quaternion = q; S.o.scale = (RE,) * 3; S.o.location = (0, 0, -RE); attr(S.o, 'heat', np.zeros(len(S.o.data.vertices), 'f4'))
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.2; l.color = (.80, .86, 1.); l.angle = .009; o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = Vector((.70, .42, -.42)).to_track_quat('-Z', 'Y').to_euler()
        r = np.random.default_rng(5); d = r.normal(0, 1, (6000, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); points('stars', d * 900, r.pareto(2.2, 6000).clip(0, 6) * .18 + .22, worb.glow('st', (.9, .93, 1.), 1.2), tone=np.ones(6000))
        # city lights, gathered in towns
        c = r.uniform(-16, 16, (420, 2)); s = r.pareto(1.3, 420).clip(.05, 12); L = np.concatenate([c[i] + r.standard_t(2.2, size=(int(60 + 260 * s[i]), 2)) * .022 * (1 + s[i]) ** .5 if True else r.normal(0, 1, (int(60 + 260 * s[i]), 2)) for i in range(420)]); k = (np.hypot(*L.T) > .2) & (np.abs(L).max(1) < 25); L = L[k]; z = np.sqrt(np.maximum(0, RE ** 2 - (L ** 2).sum(1))) - RE; points('town', np.c_[L, z + .004], r.uniform(.0013, .0032, len(L)), worb.glow('tn', (1., .55, .2), 4.), tone=r.uniform(.2, 1, len(L)))
        # thin shell of air
        v = bpy.data.materials.new('air'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); ou = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumeScatter'); p.inputs['Color'].default_value = (.25, .5, 1., 1); p.inputs['Density'].default_value = .05; t.links.new(p.outputs[0], ou.inputs['Volume']); bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=RE + .5, location=(0, 0, -RE)); a = bpy.context.object; a.data.materials.append(v); a.data.shade_smooth()
        f = bpy.data.lights.new('eye', 'POINT'); f.color = (1., .36, .08); f.energy = 60.; f.shadow_soft_size = .03; S.eye = link(bpy.data.objects.new('eye', f)); S.eye.location = (0, 0, .055)
        m = bpy.data.materials.new('storm'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); ou = nd(t, 'ShaderNodeOutputMaterial'); pv = nd(t, 'ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (.93, .94, .96, 1); pv.inputs['Density Attribute'].default_value = ''; A = lambda n: nd(t, 'ShaderNodeAttribute', attribute_name=n).outputs['Fac']; t.links.new(A('density'), pv.inputs['Density']); pv.inputs['Anisotropy'].default_value = .35; pv.inputs['Emission Color'].default_value = (1., .30, .05, 1); t.links.new(A('glow'), pv.inputs['Emission Strength']); t.links.new(pv.outputs[0], ou.inputs['Volume']); S.fog = WV.Fogs() if hasattr(WV, 'Fogs') else None; S.m = m
    def grids(S, s):
        n = NG; x = np.linspace(-HX, HX, n, dtype='f4'); X, Y = np.meshgrid(x, x, indexing='ij'); r = np.hypot(X, Y); T = 3.2 + s * .32
        ang = -T * 1.9 / (r + .16) ** 1.15; ca, sa = np.cos(ang), np.sin(ang); qx, qy = X * ca - Y * sa, X * sa + Y * ca; sm_ = lambda k, j: map_coordinates(S.tile[j], [(qx * k + 3.1) / (2 * HX) * 1024 % 1024, (qy * k + 1.7) / (2 * HX) * 1024 % 1024], order=1, mode='wrap')
        a = .6 * sm_(.9, 0) + .45 * sm_(2.6, 1); lump = map_coordinates(S.tile[1], [(X * 4 + 5) / (2 * HX) * 1024 % 1024, (Y * 4 + s * .02) / (2 * HX) * 1024 % 1024], order=1, mode='wrap')
        edge = 1.62 + .16 * a; c = np.clip((edge - r) / .5, 0, 1) * np.clip(.95 + .42 * a + .55 * np.exp(-(r / .7) ** 2), 0, 1.4); c *= 1 - np.exp(-(r / (.055 + .01 * s / 5)) ** 4)      # the hole over the funnel
        top = .125 + .022 * np.clip(a, -1.5, 2) + .016 * np.clip(lump, -1, 2.5) + .05 * np.exp(-(r / .33) ** 2) - .05 * np.exp(-(r / .09) ** 2) - .03 * np.clip(r / 1.7, 0, 1); bot = .085 - .05 * np.exp(-(r / .35) ** 2)
        nz = 40; dz = .22 / nz; z = (np.arange(nz) + .5) * dz; D = np.clip((top[..., None] - z) / (1.5 * dz), 0, 1) * np.clip((z - bot[..., None]) / (1.5 * dz), 0, 1) * c[..., None]
        fl = np.exp(-(r / .06) ** 2) * 4. + np.exp(-(r / .26) ** 2) * 9. * np.clip(.35 + .5 * a, 0, 2); G = fl[..., None] * np.exp(-((z - .075) / .055) ** 2); return (D * 95.).astype('f4'), G.astype('f4'), dz
    def frame(S, f):
        import openvdb as vdb
        s = f / 30.; D, G, dz = S.grids(s); h = 2 * HX / NG; p = f'/tmp/sp{os.getpid()}_{f}.vdb'; M = [[h, 0, 0, 0], [0, h, 0, 0], [0, 0, dz, 0], [-HX, -HX, 0, 1]]; L = []
        for n, g in (('density', D), ('glow', G)): q = vdb.FloatGrid(); q.copyFromArray(g, tolerance=1e-4); q.transform = vdb.createLinearTransform(M); q.name = n; q.gridClass = vdb.GridClass.FOG_VOLUME; L.append(q)
        vdb.write(p, grids=L)
        if getattr(S, 'v', None): bpy.data.objects.remove(S.v, do_unlink=True); os.path.exists(S.old) and os.remove(S.old)
        v = bpy.data.volumes.new('st'); v.filepath = p; v.materials.append(S.m); S.v = link(bpy.data.objects.new('st', v)); S.old = p; S.eye.data.energy = 600 * (1 + .12 * math.sin(s * 5.1) * math.sin(s * 3.3))
def CAM(s): k = .66 * (1 + .09 * s); a = -1.35 + .025 * s; return dict(eye=(3.5 * k * math.cos(a), 3.5 * k * math.sin(a), 2.1 * k), tgt=(0, 2.0 * k, .1), fov=62)
if __name__ == '__main__':
    out, fr, pct, spp = sys.argv[1:5]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); sc.cycles.volume_biased = True; S = Space(); L = [int(x) for x in fr.split(',')] if '-' not in fr else range(*map(int, fr.split('-')))
    for f in L: t0 = time.time(); S.frame(f); aim(co, CAM(f / 30), 1); aim(co, CAM((f + 1) / 30), 2); sc.frame_set(1); sc.render.filepath = f'{out}/space_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME space', f, round(time.time() - t0, 1), flush=True)
