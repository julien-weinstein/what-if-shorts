"""The professor's chalkboard, drawn stroke by stroke. draw(t) -> (image, chalk tip x, z in metres on the wall)."""
import numpy as np, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BW, BH, BZ = 5.2, 1.56, 1.45; K = 420; W, H = int(BW * K), int(BH * K); FONT = glob.glob('/home/user/what-if-shorts/out/font/package/**/*.ttf', recursive=True)[0]; CH = (236, 238, 228); YE = (250, 214, 92)
_g = np.random.default_rng(1); GRAIN = np.asarray(Image.fromarray((_g.random((H // 2, W // 2)) * 255).astype('u1')).resize((W, H), Image.BILINEAR)) / 255.
SM = np.asarray(Image.fromarray((_g.random((9, 26)) * 255).astype('u1')).resize((W, H), Image.BICUBIC)) / 255.; BASE = (np.array([38, 66, 54]) * (1 + .22 * (SM[..., None] - .5) + .05 * (GRAIN[..., None] - .5)) + 7 * SM[..., None])
def px(x, z): return (x + BW / 2) * K, (BH / 2 - (z - BZ)) * K
def loop(cx, cz, r, lump, seed, n=90): g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi * 1.03, n); q = r * (1 + lump * sum(math.sin(1.7 * k + seed) * np.cos(k * a + seed * k) / k ** .7 for k in range(2, 6))); return np.stack([cx + q * np.cos(a + 2), cz + q * np.sin(a + 2) * .86], 1)
def seg(a, b, n=20): return np.linspace(a, b, n)
ROCK = loop(-1.75, 1.60, .36, .13, 3); EARTH = loop(1.55, 1.55, .40, .0, 1)
LAND = [loop(1.42, 1.66, .13, .3, 5, 40), loop(1.66, 1.42, .11, .3, 8, 40)]; CR = [loop(-1.85, 1.70, .07, .1, 2, 24), loop(-1.62, 1.53, .09, .1, 4, 24), loop(-1.86, 1.45, .045, .1, 6, 24)]
ARR = [seg((-1.25 + .22 * i, 1.60), (-1.13 + .22 * i, 1.60), 4) for i in range(11)]; HEAD = [seg((1.0, 1.70), (1.13, 1.60), 6), seg((1.13, 1.60), (1.0, 1.50), 6)]
# (start, end, kind, data)
STEPS = [(.2, 1.9, 'line', [ROCK], CH), (1.95, 2.5, 'line', CR, CH), (2.7, 3.6, 'text', ('1.3 km wide', -2.25, 1.02, .24), CH), (3.9, 5.4, 'text', ('4,400,000,000 tons', -.80, 1.02, .24), CH), (5.7, 6.5, 'line', [EARTH], CH), (6.5, 7.0, 'line', LAND, CH), (7.3, 8.3, 'line', ARR + HEAD, YE), (8.5, 9.2, 'text', ('JUNE 19', -.42, 1.76, .27), YE)]
def draw(t):
    im = Image.new('L', (W, H), 0); iy = Image.new('L', (W, H), 0); tip = None
    for a, b, kind, d, col in STEPS:
        k = min(1, max(0, (t - a) / (b - a)))
        if k <= 0: continue
        dr = ImageDraw.Draw(iy if col == YE else im)
        if kind == 'line':
            n = sum(len(p) for p in d); m = int(round(k * n))
            for p in d:
                q = p[:max(0, m)]; m -= len(p)
                if len(q) > 1: dr.line([px(*c) for c in q], fill=255, width=9, joint='curve')
                if len(q): tip = q[-1]
        else:
            s, x, z, h = d; f = ImageFont.truetype(FONT, int(h * K)); w = f.getlength(s); T = Image.new('L', (W, H), 0); ImageDraw.Draw(T).text(px(x, z + h * .5), s, font=f, fill=255, stroke_width=1); X = px(x, z)[0] + w * k; A = np.asarray(T).copy(); A[:, int(X):] = 0; tg = iy if col == YE else im; tg.paste(Image.fromarray(np.maximum(np.asarray(tg), A))); tip = (x + w * k / K, z + .05 * math.sin(t * 22))
    out = BASE
    for I, c in ((im, CH), (iy, YE)): a = np.asarray(I.filter(ImageFilter.GaussianBlur(1.1))) / 255. * (.62 + .5 * GRAIN); s = np.asarray(I.filter(ImageFilter.GaussianBlur(9))) / 255. * .16; a = np.clip(a + s, 0, 1)[..., None]; out = out * (1 - a) + np.array(c) * a
    return Image.fromarray(np.clip(out, 0, 255).astype('u1')), tip
def tip(t): return draw(t)[1]
if __name__ == '__main__':
    import os, sys, concurrent.futures as cf
    os.makedirs('out/a67/board', exist_ok=True); N = 318
    def one(i): im, tp = draw(i / 30); im.save(f'out/a67/board/{i:04d}.jpg', quality=93); return tuple(tp) if tp is not None else (-2.2, 1.6)
    with cf.ProcessPoolExecutor(2) as p: np.save('out/a67/tips.npy', np.array(list(p.map(one, range(N), chunksize=8))))
