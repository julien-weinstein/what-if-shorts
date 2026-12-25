# Thumbnail scene: the detailed car, bent by the real 200 km/h run, with the pieces of the real 400 km/h run.  blender python thumb_scene.py PCT SPP -> out/dc/thumb.png
import sys, os; sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']; import numpy as np, math; pct, spp = int(sys.argv[1]), int(sys.argv[2])
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from softkit import *; import softkit as K, jsets as J
sc, co = setup(pct, spp, bounces=4, blur=0); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .55
J.sky(42, 215, .115); K.build_car(J, ''); [setattr(o, 'hide_render', True) for L in K.JD for o in L]
rot = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1); Z = np.load('out/bl/dbl/200.npz'); dt = float(Z['dt']); k = int(.075 / dt); X = rot(Z['X'][k]).astype(float); X[:, 2] += .0
AW = Z['AW'][k]; Wx = rot(AW[:, :3]); kf = [(f, X, Z['A'][k], Wx, np.array([0., 1, 0])) for f in (1, 2)]; K.put_car(X, X * 0, kf)
cm, t, b = mat('conc', rough=.9); t.links.new(ramp(t, noise(t, 1.4, 12., .6), [(.3, (.30, .29, .27)), (.7, (.50, .49, .46))]), b.inputs['Base Color']); bump(t, b, noise(t, 9., 8.), .35, .02); boxes('wall', [(0, 1.52, 3.5)], [(24, 3, 7)], cm); boxes('seam', [(x, .012, 3.5) for x in range(-10, 11, 4)], [(.05, .03, 7)] * 6, J.M_('sm', (.10, .10, .10), .9))
am, t, b = mat('asph', rough=.85); t.links.new(ramp(t, noise(t, 1.1, 10., .62), [(.32, (.075, .073, .072)), (.7, (.14, .135, .13))]), b.inputs['Base Color']); boxes('road', [(0, -150, -.05)], [(600, 304, .1)], am)
M = np.load('out/bl/dbl/m400.npz'); g = np.random.default_rng(4); q = rot(M['X'][int(len(M['X']) * .62)]).astype(float); kk = M['K']; i = g.permutation(len(q))[:900]; q, kk = q[i], kk[i]; s = g.uniform(.03, .15, len(q)); ok = np.linalg.norm(q[:, [0, 2]] - [0, .7], axis=1) > .9; q, kk, s = q[ok], kk[ok], s[ok]
for a, m in ((0, bpy.data.materials['cpaint']), (1, J.M_('glb', (.5, .7, .75), .08, spec=1.)), (2, J.M_('stl', (.35, .35, .37), .35, metal=1.)), (3, J.M_('tr', (.05, .05, .055), .6)), (4, J.M_('tr2', (.02, .02, .02), .8))):
    j = kk == a
    if j.sum(): n = int(j.sum()); o = boxes(f'pc{a}', np.zeros((n, 3)), np.ones((n, 3)), m); setco(o, tumble(q[j], np.stack([s[j] * g.uniform(.6, 1.6, n), s[j] * g.uniform(.5, 1.2, n), s[j] * .15], 1), g.uniform(0, 6.28, (n, 2))))
aim(co, dict(eye=(5.6, -6.6, 1.0), tgt=(-.05, -.6, 1.72), fov=31), 1); sc.frame_set(1); r.filepath = os.path.abspath('out/dc/thumb.png'); bpy.ops.render.render(write_still=True)
