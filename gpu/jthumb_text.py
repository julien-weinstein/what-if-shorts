# lettering of the thumbnails of #14 and #201: python3 gpu/jthumb_text.py film|tower PICTURE OUT.jpg [zoom x0 y0]
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont, ImageFilter
st, f, out = sys.argv[1:4]; z, x0, y0 = map(float, sys.argv[4:7]) if len(sys.argv) > 4 else (1, 0, 0); W, H = (1920, 1080) if st == 'film' else (1080, 1920)
a = cv2.imread(f); h, w = a.shape[:2]; a = a[int(y0 * h):int((y0 + 1 / z) * h), int(x0 * w):int((x0 + 1 / z) * w)]; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype('f4') / 255
a = np.clip(a * 1.15, 0, 1); g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.45, 0, 1); a = np.clip(a + .3 * (a - .45) * (1 - np.abs(2 * a - 1)) * 2, 0, 1); a = np.clip(a + .6 * (a - cv2.GaussianBlur(a, (0, 0), 2.2)), 0, 1)
im = Image.fromarray((a * 255).astype('u1')).convert('RGBA'); F = lambda s: ImageFont.truetype(bpost.FB, s)
def T(x, y, s, z, c, an='lt'):
    l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((x, y), s, font=F(z), fill=c, anchor=an, stroke_width=z // 13, stroke_fill='#14121a'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * .6)); im.alpha_composite(sh); im.alpha_composite(l)
if st == 'film': T(55, 45, '30×', 340, '#ffd23c'); T(60, 385, 'BIGGER', 185, '#ffffff')
else: T(W // 2, 250, '10 KM', 300, '#ffd23c', 'mt'); T(W // 2, 545, 'SKYSCRAPER', 142, '#ffffff', 'mt')
im.convert('RGB').save(out, quality=92)
