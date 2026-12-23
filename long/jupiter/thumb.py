"""Thumbnail: WH=1920x1080 python3 long/jupiter/thumb.py -> videos/jupiter-hits-earth-long-thumb.jpg (1280x720)"""
import os, sys; os.environ['WH'] = '1920x1080'; R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, R + '/cine'); from kit3d import *
def fn(s, u, d):
    s.sun = nrm([-.30, .42, .88]); c = v3(9.2, -1.2, -5.5); n = nrm([-.90, .06, .42]); hp = c + n * 10.97; s.body(c, 10.97, 5, rotZ(-.12) @ rotY(2.4)); s.body(hp + n * .80, 1.25, 0, facing(-85, 15, [0, .1, 1]), burn=.10, cloud=.8, seed=4); t = .42; s.heat(hp, 1.5, .5, ring=2.4, ringw=.3, temp=1.7); s.vol(hp, n, 0, r0=1.25, len=2.0, ang=.65, thick=.16, dens=3.2, temp=1.75, t=1); s.light(hp + n + v3(0, 0, 1.5), [6, 2.8, 1.1]); ejecta(s, .6, 3600, 5, hp, n, 1.0, v=(.6, 4.2), ang=(.05, .9), size=.022, heat=1.9)
    s.cam([-1.0, .2, 9.2], [-1.0, 0, 0], 54, roll=-4); s.exp = .92; s.text([('WHAT KILLS', 1, WHT), ('YOU FIRST?', 1, YEL)], 235, 190, WHT, 0, x=610)
class M: SHOTS = [('t', 1., fn)]
Image.fromarray(frame(M, 0., 0, 6, 1., ThreadPoolExecutor(2))).resize((1280, 720), Image.LANCZOS).save(R + '/videos/jupiter-hits-earth-long-thumb.jpg', quality=93)
