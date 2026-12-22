"""Channel art on the cine engine: python3 art/make_art.py  -> art/avatar.png (800x800), art/banner.png (2560x1440; text inside the 1235x338 area every device shows)"""
import os, sys; R = os.path.dirname(os.path.abspath(__file__)) + '/..'; sys.path.insert(0, R + '/cine')
from kit3d import *
def shoot(s, w, h, spp, pool): return trace(s, s, 1, spp, 3, w, h, pool)[0]
def avatar(pool):
    s = Shot(); b = nrm([.80, .42, .42]); s.sun = nrm([-.75, .35, .62]); s.set(starI=.35, sunI=3.6); s.body([0, 0, 0], 1, 0, facing(-85, 22, [0, 0, 1]), cloud=.8, night=1.5, crack=.35)
    s.heat(b * 1.02, 1.0, .36, temp=1.02); s.vol(b * .55, b, 1, len=.62, dens=1.2, temp=1.15, t=.7); s.light(b * 2.0, [1.0, .4, .12]); ejecta(s, .55, 900, 5, b * .9, b, .45, v=(.2, 1.1), ang=(.1, 1.3), size=.012, heat=1.7)
    s.cam([.10, .05, 4.1], [.10, .05, 0], 35); s.exp = 1.0; s.bloom = .7; im = finish(shoot(s, 1600, 1600, 4, pool), s, 1, 0); Image.fromarray(im).resize((800, 800), Image.LANCZOS).save(R + '/art/avatar.png')
def banner(pool):
    w, h = 2560, 1440; m = load(R + '/shorts3d/twin-earth.py'); a = Shot(); a.sun = m.SUN; t = .55; m.pair(a, -.10 - .20 * t, tilt=.9); ax = nrm([math.cos(.9), math.sin(.9), 0]); r = .32 + .42 * t
    a.set(sdf=1, smk=.16, disp=.05, starI=0); a.heat([0, 0, 0], r + .12, .30, ring=r + .65, ringw=.05, temp=1.55); a.vol([0, 0, 0], ax, 0, r0=r * .75, len=1.1, ang=-.10, thick=.08, dens=5.5, temp=1.5, t=.8); a.vol([0, 0, 0], ax, 1, len=r * 1.35, dens=3, temp=1.6, t=t); a.light([0, 0, .6], [2.4, 1.1, .4]); ejecta(a, t + .2, 2600, 3, [0, 0, 0], ax, r * .8, v=(.25, 1.6), ang=(-.35, .35), size=.011, heat=1.7)
    a.cam([6.6, 0, 15.2], [6.6, 0, 0], 62)
    b = Shot(); r0 = 46; b.set(ground=2, starI=.9, bhOut=15, bhBright=.62, bhSpin=1.3); el = .15; o = v3(0, math.sin(el), -math.cos(el)) * r0; b.cam(o, [0, 0, 0], 82, roll=0); c = b.C; f = nrm(c[3] - c[1] * .58 - c[2] * .165); rt = nrm(np.cross(f, [0, 1, 0])); u = np.cross(rt, f); g = math.radians(9); b.C = (o, rt * math.cos(g) + u * math.sin(g), u * math.cos(g) - rt * math.sin(g), f, c[4])
    B = shoot(b, w, h, 4, pool); img = shoot(a, w, h, 4, pool) + B; x = np.linspace(-1, 1, w)[None, :, None]; y = np.linspace(-1, 1, h)[:, None, None]; img *= 1 - .72 * np.exp(-(x / .36) ** 4 - (y / .32) ** 4); a.bloom = .7; im = np.ascontiguousarray(finish(img.astype(np.float32), a, 1, 0))
    put(im, textimg((('WHAT IF,', 1, WHT), ('THOUGH?', 1, YEL)), 118, WHT), w / 2, h / 2 - 34); put(im, textimg((('Earth-ending what-ifs. Real science.', 1, WHT),), 42, WHT), w / 2, h / 2 + 122); Image.fromarray(im).save(R + '/art/banner.png', optimize=True); return im
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as p: avatar(p); banner(p)
    A = Image.open(R + '/art/avatar.png'); B = Image.open(R + '/art/banner.png'); S = Image.new('RGB', (1600, 1330), (24, 24, 24)); S.paste(B.resize((1600, 900)), (0, 0)); S.paste(B.crop((0, 508, 2560, 932)).resize((1600, 265)), (0, 910)); q = Image.new('L', (400, 400), 0); ImageDraw.Draw(q).ellipse([0, 0, 400, 400], fill=255); x = 10
    for z in (140, 88, 48, 28): S.paste(A.resize((z, z), Image.LANCZOS), (x, 1184), q.resize((z, z))); x += z + 20
    S.paste(B.crop((662, 551, 1897, 889)).resize((511, 140)), (420, 1184)); os.makedirs(R + '/out/preview', exist_ok=True); S.save(R + '/out/preview/art.jpg', quality=92)
