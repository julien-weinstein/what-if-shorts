"""Long-form #4: What if you fell into TON 618?   WH=1920x1080 python3 cine/cine.py long/ton-618/fell-into-ton-618.py render
TON 618: ~40 billion solar masses (Ge et al. 2019; 66 billion in Shemmer et al. 2004). rs = 2.953 km x 40e9 = 1.18e11 km = 790 AU (26x Neptune's 30 AU). rs/c = 4.56 days.
Free fall from rest far away (r in units of rs): speed past a hovering observer = c/sqrt(r): 18% at 30 rs, 58% at 3 rs. Proper time to the horizon = 2/3 (r^1.5 - 1) rs/c: 497 days, 12.8 days at 3 rs,
  2.55 days at 1.5 rs. Horizon to centre: 2/3 rs/c = 3.04 days; the longest possible is pi/2 rs/c = 7.2 days.
Tides head to foot (2 m) = c^2/rs^2 x 2 m = 1.3e-11 m/s^2, ~1.3e-12 g, at the horizon. A 10-Sun hole: ~2e7 g. 10 g is reached ~6 million km out, 0.095 s before the end.
Voyager 1, 17 km/s: 2 rs in ~440 years. Light travel time ~10.8 billion years (z = 2.22). Inner disc edge 3 rs, orbital speed there c/2. Photon sphere 1.5 rs.
Falling view (Painleve-Gullstrand rays): the shadow is 84 deg across at the horizon, against the whole sky for someone hovering there; near the centre the sky is squeezed to a ring around the waist
  (redshifted overhead, black below). Sources: Hamilton & Polhemus 2010; Riazuelo 2019. A free faller does not see the outside universe's whole future."""
import os, sys, math; D_ = os.path.dirname(os.path.abspath(__file__)); from kit3d import *; import narrated, cine
AU = 790; TL = narrated.timeline(D_, extra=dict(title=1.2, crossed=1.2, band=2.5, unknown=1.0, rain=.5)); SC = {n: (a, d) for n, a, d in TL['scenes']}
def view(s, r, look=180, side=0, fov=70, roll=-10, el=.14, az=0, bright=None, exp=.85, star=1.2, rain=1, sh=0., u=0, **k):
    """camera at radius r (rs = 1). look: degrees from straight up (180 = straight down the hole); side: turns the sideways direction (0 = above the disc plane)"""
    if bright is None: bright = .10 + .42 * ss(4, 30, r)
    s.set(ground=2, starI=star, **{**dict(bhOut=15, bhBright=bright, bhSpin=1.3, bhRain=rain), **k}); er = v3(math.sin(az)*math.cos(el), math.sin(el), -math.cos(az)*math.cos(el)); n = v3(0, 1, 0); t1 = nrm(n - er * (n @ er)); t2 = np.cross(er, t1); a, b = math.radians(look), math.radians(side)
    t = t1 * math.cos(b) + t2 * math.sin(b); d = er * math.cos(a) + t * math.sin(a); up = t1 if abs(math.cos(a)) > .75 else er; o = er * r; q = shake(u, sh); s.cam(o, o + d + q, fov, roll, up=up); s.exp = exp; s.bloom = .55 - .2 * ss(1/4, 1/1.6, 1/r) * rain; s.set(bhGlow=.026 * ss(1/4, 1/1.6, 1/r) * rain)   # constant from 1.6 rs inward: nothing may change at the horizon
# ---- on-screen text and flight readout
def num(x): return f'{x:,.0f}'
_pan = {}
def panel(img, rows, op=1.):
    x, y = 64, 56
    for a, b, col in rows: put(img, _tl(a, 30, '#c8d2e2'), x + 300, y + 16, 1, op); put(img, _tl(b, 60, col), x + 300, y + 70, 1, op); y += 134
def _tl(t, size, col):
    k = (t, size, col)
    if k not in _pan:
        if len(_pan) > 900: _pan.clear()
        f = font(size, 'ExtraBold'); a = Image.new('RGBA', (600, int(size * 2)), (0, 0, 0, 0)); m = Image.new('L', a.size, 0); ImageDraw.Draw(a).text((4, size * .4), t, font=f, fill=col); ImageDraw.Draw(m).text((4, size * .4), t, font=f, fill=255, stroke_width=2, stroke_fill=255); A = np.asarray(a).astype(np.float32) / 255; h = np.clip(cv2.GaussianBlur(np.asarray(m).astype(np.float32) / 255, (0, 0), 4) * 1.6, 0, 1) * .7; al = A[..., 3:4]; _pan[k] = np.dstack([A[..., :3] * al, al + h[..., None] * (1 - al)])
    return _pan[k]
def days(r): return 2/3 * (r ** 1.5 - 1) * 4.56
def dstr(x): return f'{x:,.0f} days' if x >= 10 else f'{x:.1f} days' if x >= 1 else f'{x*24:.1f} hours' if x * 24 >= 1 else f'{x*1440:.1f} minutes' if x * 1440 >= 1 else f'{x*86400:.2f} seconds'
def hud(mode):
    def f(img, u, d, r):
        v = f'{100 / math.sqrt(r):.0f}% of light'
        if mode == 'out': rows = [('TO THE EDGE', num(round((r - 1) * AU, -2 if r > 5 else -1)) + ' AU', '#ffffff'), ('YOUR SPEED', v, CYA), ('TIME UNTIL THE EDGE', dstr(days(r)), YEL)]
        elif mode == 'off': rows = [('TO THE EDGE', '? ? ?', ORA), ('CAN YOU SPOT IT?', '', '#ffffff')]
        else: rows = [('PAST THE EDGE', 'NO WAY BACK', ORA), ('TIME LEFT', dstr(2/3 * r ** 1.5 * 4.56), YEL)]
        panel(img, rows, min(1, u * 3 + .2))
    return f
def subtitle(img, t):
    for a, b, x in TL['phrases']:
        if a <= t < b: T = textimg((x,), 46, WHT); put(img, T, W / 2, 1000, min(1, 1700 / T.shape[1]), min(1, .4 + (t - a) * 9))
def big(s, a, b=None, col=YEL, at=.4, x=None, y=230, size=120, out=99): s.text([(a, 1, col)] + ([(b, .36, WHT)] if b else []), y, size, col, at, out, x=x)
# ---- scenes: fn(s, u, d, k) with k = u/d; returns r when the readout needs it
def g(a, b, k): return a * (b / a) ** k     # fall: geometric in r
def hook(s, u, d, k): r = g(3.4, 2.1, k); view(s, r, 172, 20, 92, -22 + 8*k, .10, .3 + .02*u, sh=.012, u=u); s.text([('What if you fell into', .5, WHT), ('TON 618?', 1, ORA)], 200, 150, ORA, 0.0, 5.0)
def dare(s, u, d, k): view(s, g(1.9, 1.75, k), 128 - 12*k, 140, 100, 16 - 5*k, .22, 1.2, bright=.2, sh=.006, u=u)
def title(s, u, d, k): view(s, 30 - 5*k, 174, 0, 62, -14 + 3*k, .13 + .05*k, .6, rain=0, exp=.9); s.text([('TON 618', 1, ORA), ('40 billion Suns in one black hole', .27, WHT)], 190, 170, ORA, .5, d - 2.5)
def mass(s, u, d, k): view(s, 40 - 5*k, 176, 90, 54, 9, .32 - .12*k, 1.6, rain=0); big(s, '40 BILLION SUNS', None, YEL, .7, y=180, size=130)
def solar(s, u, d, k):
    z = 1 + 1.6 * ss(0, d, u); view(s, 34, 180, 0, 50 / z, 6, .42, 2.4, rain=0); x, y, _, pr = s.proj(np.zeros((1, 3)), W, H); R = 30 / AU * pr[0]; q = ss(.25*d, .45*d, u)
    if q > 0: s.post = lambda im, uu, dd: orbits(im, x[0], y[0], R, q)
def orbits(im, x, y, R, q):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(o); a = int(255*q); r = max(4, R); dr.ellipse([x-r, y-r, x+r, y+r], outline=(127, 224, 255, a), width=3); dr.line([(x + r + 6, y - 4), (x + 330, y - 150)], fill=(127, 224, 255, a), width=3); im = Image.fromarray(im); im.paste(o, (0, 0), o); im = np.asarray(im).copy(); put(im, textimg(('our whole solar system',), 44, WHT), x + 520, y - 176, 1, q); return im
def voyager(s, u, d, k): view(s, 11 - 1.0*k, 152, 75, 88, -10, .16, .5 + .06*u, rain=0, bright=.34); big(s, '440 YEARS', 'to cross it at Voyager speed', CYA, 1.2, y=200)
def quasar(s, u, d, k): view(s, 20 - 9*k, 172, 30, 74, 14 - 10*k, .07 + .10*k, 3 + .25*k, rain=0, bright=.62 - .2*k, bhSpin=1.8); big(s, '10 BILLION YEARS', 'this light has been traveling', YEL, d*.60, y=190, size=108)
def rules(s, u, d, k): view(s, 30 - 6*k, 180, 0, 66, 40*k, 1.25 - .5*k, 0, rain=0, bright=.62 - .32*ss(.35*d, .5*d, u))
def far(s, u, d, k): r = g(30, 24, k); view(s, r, 176, 0, 60, -12, .14); return r
def warp(s, u, d, k): r = g(24, 17, k); view(s, r, 177, 0, 46, -8 + 4*k, .12); big(s, 'THE BACK OF THE DISC', 'bent up and over', ORA, 1.0, x=1400, y=190, size=74, out=d - .4); return r
def side(s, u, d, k): r = g(17, 11, k); view(s, r, 171, 60, 66, 4, .12, .2); return r
def ring(s, u, d, k): r = g(11, 8.5, k); view(s, r, 180, 0, 44 - 14*k, 2, .11, .2, bright=.10); return r
def rain(s, u, d, k):
    r = g(7.0, 5.6, k); split = ss(.12*d, .17*d, u) * (1 - ss(.94*d, .98*d, u)); view(s, r, 180, 0, 76, 0, .13, .3, bright=.085)
    if split > 0:
        def f(img, dep, fr, uu, pool):
            z = Shot(); view(z, r, 180, 0, 76, 0, .13, .3, bright=.085, rain=0); h, w = img.shape[:2]; a, _ = trace(z, z, fr, 2, s.tm, w, h, pool); m = w // 2; q = w // 4; L = np.roll(a, -0, 1)[:, q:q+m]; R = img[:, q:q+m]; o = img.copy(); o[:, :m] = L; o[:, m:] = R; o[:, m-2:m+2] = 1.5; return img * (1 - split) + o * split
        s.over = f; s.text([('STANDING STILL', 1, WHT)], 800, 58, WHT, .17*d, .95*d, x=480); s.text([('FALLING', 1, ORA)], 800, 58, ORA, .17*d, .95*d, x=1440)
    return r
def isco(s, u, d, k): r = g(3.0, 2.3, k); view(s, r, 160 - 10*k, 25, 100, -14, .12, .8, sh=.004, u=u); return r
def photon(s, u, d, k): r = g(1.52, 1.44, k); view(s, r, 136 - 22*k, 95 + 20*k, 108, 8, .16, 1.4, bright=.14); return r
def signal(s, u, d, k):
    view(s, 10.5, 180, 0, 52, -5, .16, .9, rain=0, bright=.13); a = 1 - .55*ss(.3*d, d, u); x, y = W/2 - 128, H/2 - 118; im = lambda img, uu, dd: beacon(img, x, y, a, k, uu); s.post = im
def beacon(img, x, y, a, k, u):
    c = np.float32([255, 215 - 170*k, 160 - 140*k]); per = 1.1 + 2.2*k; ph = (u % per) / per; pu = .35 + .65 * (.5 + .5*math.cos(6.283*ph)); yy, xx = np.mgrid[0:240, 0:240].astype(np.float32) - 120; R2 = xx*xx + yy*yy; gl = (1.6*np.exp(-R2 / 60) + .5*np.exp(-R2 / 700)) * a * pu; rg = np.exp(-(np.sqrt(R2) - 12 - 90*ph)**2 / 6) * (1 - ph) * .5 * a; o = img.astype(np.float32); X, Y = int(x) - 120, int(y) - 120; o[Y:Y+240, X:X+240] += (gl + rg)[..., None] * c; o = np.clip(o, 0, 255).astype(np.uint8); put(o, textimg(('you, seen from home',), 38, WHT), x - 260, y - 90, 1, .95); return o
def off(s, u, d, k): r = g(1.42, 1.30, k); view(s, r, 168 - 22*k, 40, 104, -6, .16, 1.4); return r
def calm(s, u, d, k): r = g(1.30, 1.16, k); view(s, r, 146 - 40*k, 40 + 60*k, 104, -6 + 10*k, .16, 1.4, bright=.13); return r
def tides(s, u, d, k): r = g(1.16, .93, k); view(s, r, 106 + 40*ss(.1, .9, k), 100 + 40*k, 104, 4 - 12*k, .16, 1.4, bright=.13); return r
def crossed(s, u, d, k): r = g(.93, .90, k); view(s, r, 146 + 10*k, 140, 104, -8, .16, 1.4, bright=.13); big(s, 'YOU CROSSED IT', None, ORA, .15, y=300, size=150); return r
def replay(s, u, d, k):
    q = clamp(u / d * 1.15); r = g(1.12, .93, q); kk = clamp((math.log(1.16) - math.log(r)) / (math.log(1.16) - math.log(.93))); view(s, r, 106 + 40*ss(.1, .9, kk), 100 + 40*kk, 104, 4 - 12*kk, .16, 1.4, bright=.13); dist = (r - 1) * AU
    def f(img, uu, dd):
        img = np.ascontiguousarray(img); panel(img, [('REPLAY', f'{abs(dist):,.0f} AU ' + ('to go' if dist > 0 else 'too late'), CYA if dist > 0 else ORA)]); e = math.exp(-((dist) / 9)**2)
        if e > .03: put(img, textimg((('RIGHT HERE', 1, ORA),), 130, ORA), W/2, 300, 1, min(1, e * 1.5))
        return img
    s.post = f
def time_(s, u, d, k): r = g(.90, .74, k); view(s, r, 172, 0, 108, -8 + 12*k, .16, 1.4); return r
def engine(s, u, d, k): r = g(.74, .60, k); view(s, r, 172 - 45*k, 270, 106, 4 + 14*k, .16, 1.4, sh=.03 * (1 - k), u=u, bright=.12); return r
def myth(s, u, d, k): r = g(.60, .42, k); view(s, r, 92 - 14*k, 270, 104, 8 - 6*k, .16, 1.4, star=2.0, bright=.12, exp=1.0); return r
def squeeze(s, u, d, k): r = g(.42, .14, k); view(s, r, 84 + 8*k, 270 - 40*k, 112, 2, .16, 1.4, star=2.2, bright=.14, exp=1.0); return r
def band(s, u, d, k): r = g(.14, .035, k); view(s, r, 91, 230 - 90*k, 118, 5 - 5*k, .16, 1.4, star=2.4, bright=.2, exp=1.05); return r
def lastsec(s, u, d, k): r = g(.035, .00005, k); view(s, r, 91, 140, 118 - 6*k, 0, .16, 1.4, star=2.4, bright=.3, exp=1.1, sh=.05*k*k, u=u); return r
def unknown(s, u, d, k): view(s, .00005, 91, 140, 112, 0, .16, 1.4, star=2.4, bright=.3, exp=1.1 * (1 - ss(0, .9, u))); q = INF - SC['unknown'][0]; big(s, '?', None, WHT, 1.4, y=470, size=280, out=q); big(s, '∞', None, WHT, q, y=470, size=330)
def frozen(s, u, d, k): view(s, 12 - 1.5*k, 180, 0, 50, -5, .16, .9, rain=0, bright=.13); q = 1.05 - .05*k; s.post = lambda img, uu, dd: beacon(img, W/2 - 112, H/2 - 104, .5 * (1 - .75*k), 1.0, uu)
def last(s, u, d, k): r = g(4.2, 3.4, k); view(s, r, 172, 20, 92, -28 + 6*k, .10, .3, sh=.004, u=u); big(s, 'DID YOU SPOT IT?', None, ORA, .5, y=250, size=130); s.fade = ss(d - 1.2, d, u)
INF = next(a for a, b, x in TL['phrases'] if 'infinity' in x)
FN = {n: globals()[n if n != 'time' else 'time_'] for n in SC}
HUD = {**{n: hud('out') for n in 'far warp side ring rain isco photon'.split()}, **{n: hud('off') for n in 'off calm tides'.split()}, **{n: hud('in') for n in 'time engine myth squeeze band lastsec'.split()}}
def wrap(n, a, dd):
    def fn(s, u, d):
        s.tm = u; k = clamp(u / d); r = FN[n](s, u, d, k); inner = s.post
        def post(img, uu, _):
            if inner: img = inner(img, uu, d)
            img = np.ascontiguousarray(img); img = img if img.flags.writeable else img.copy()
            if n in HUD and r: HUD[n](img, uu, d, r)
            subtitle(img, a + uu); return img
        s.post = post
    return fn
X = dict(hook=[(0, 'boom', 1.2), (0, 'rumble', .6, 6)], dare=[(0, 'whoosh', .5)], title=[(0, 'riser', .7, 2.5), (0, 'boom', 1.2)], mass=[(0, 'whoosh', .4), (.7, 'hit', .7)], solar=[(0, 'whoosh', .4)], voyager=[(0, 'whoosh', .5), (1.2, 'hit', .4)], quasar=[(0, 'roar', .5, 8)], rules=[(0, 'whoosh', .5)], far=[(0, 'hit', .9), (0, 'wind', .35, 9)], warp=[(0, 'whoosh', .4)], side=[(0, 'whoosh', .5)], ring=[(0, 'whoosh', .35)], rain=[(0, 'wind', .5, 12)],
  isco=[(0, 'boom', .9), (0, 'rumble', .5, 8)], photon=[(0, 'whoosh', .6)], signal=[(0, 'hit', .4)], off=[(0, 'suck', .6, 2), (0, 'heart', .5, 6)], calm=[(0, 'heart', .6, 7)], tides=[(0, 'wind', .25, 8)], crossed=[(.15, 'boom', 1.3)], replay=[(0, 'suck', .5, 1.2), (0, 'rumble', .4, 6)], time=[(0, 'whoosh', .5)], engine=[(0, 'roar', .8, 6)], myth=[(0, 'whoosh', .4)], squeeze=[(0, 'rumble', .6, 9)], band=[(0, 'hit', .5), (0, 'wind', .4, 9)],
  lastsec=[(0, 'heart', .8, 8), (0, 'rumble', .5, 9)], unknown=[(0, 'riser', 1.0, 4), (0, 'boom', 1.2)], frozen=[(0, 'whoosh', .4)], last=[(0, 'boom', .9)])
SHOTS = [(n, d, wrap(n, a, d), [list(c) for c in X.get(n, [])]) for n, a, d in TL['scenes']]
SPP = 2; RES = {n: 1.0 for n in SC}
def AUDIO(cues, out):
    c, dc = SC['crossed']; u, _ = SC['unknown']
    narrated.mix(D_, TL, cues, out, dict(cold=(31, 80, 1, 1.), scale=(31, 72, 0, .9), approach=(33, 84, 1, .9), close=(29, 92, 1, 1.), line=(26, 60, 0, .5), inside=(28, 76, 1, .95), end=(31, 88, 1, 1.)), quiet=[(c - 1.2, c + .1), (u + .5, u + 3)])
if __name__ == '__main__': [print(f'{n:9s} {a:7.2f} {d:6.2f}') for n, a, d in TL['scenes']]
