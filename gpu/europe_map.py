"""Sharp Europe for the orbit view: Natural Earth NE2_HR_LC_SR_W.tif (public domain, naturalearth.s3.amazonaws.com) with Blue Marble colours.   python3 gpu/europe_map.py NE2.tif out/mw/earth4k.jpg out/mw/europe.png"""
import sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; Image.MAX_IMAGE_PIXELS = None
src, bm, out = sys.argv[1:4]; im = Image.open(src); print(im.size, im.mode); W, H = im.size; L0, L1, B0, B1 = -45, 65, 15, 80; k = W / 360; box = (int((L0 + 180) * k), int((90 - B1) * k), int((L1 + 180) * k), int((90 - B0) * k)); a = np.asarray(im.crop(box).convert('RGB')).astype('f4') / 255; h, w = a.shape[:2]
b = Image.open(bm).convert('RGB'); s = b.size[0] / 360; c = np.asarray(b.resize((w, h), Image.BICUBIC, box=((L0 + 180) * s, (90 - B1) * s, (L1 + 180) * s, (90 - B0) * s))).astype('f4') / 255
sea = np.clip((a[..., 2] - a[..., 0] - .02) / .06, 0, 1); sea = np.clip(gf(sea, .6) * 1.3 - .15, 0, 1)[..., None]
bs = np.clip((c[..., 2] - c[..., 0] - .0) / .05, 0, 1)      # sea in the coarse picture
def fill(x, m, r=22): q = gf(m, r) + 1e-4; y = np.stack([(gf(x[..., i] * m, r) + 1e-4 * (.16, .17, .09)[i]) / q for i in range(3)], -1); return y
land = fill(c, 1 - bs, 14); lum = a.mean(-1); d = lum / (gf(lum * (1 - sea[..., 0]), 26) / (gf(1 - sea[..., 0], 26) + 1e-3) + 1e-3); ch = a / (lum[..., None] + 1e-3); chb = np.stack([gf(ch[..., i], 40) for i in range(3)], -1)
land = np.maximum(land * 1.35 + .02, [.12, .13, .07]) * np.clip(d, .35, 1.9)[..., None] ** 1.5 * (ch / chb) ** 1.6
deep = np.array([.012, .045, .125]) * 1.0; lw = a.mean(-1); shelf = np.clip((lw - np.percentile(lw[sea[..., 0] > .9], 8)) / (np.percentile(lw[sea[..., 0] > .9], 97) - np.percentile(lw[sea[..., 0] > .9], 8)), 0, 1)[..., None]; water = deep + shelf ** 1.6 * np.array([.012, .075, .10])
x = land * (1 - sea) + water ** (1 / 1.35) * sea; x = np.clip(x, 0, 1); y, z = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(y, h - 1 - y), np.minimum(z, w - 1 - z)) / 300.; al = np.clip(e, 0, 1)
Image.fromarray((np.dstack([x, al]) * 255).astype('u1'), 'RGBA').save(out); t = Image.fromarray((x * 255).astype('u1')); t.crop((1900, 900, 4400, 2300)).resize((1400, 784)).save(out[:-4] + '_test.jpg'); print(w, h)
