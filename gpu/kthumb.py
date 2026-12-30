# thumbnail of #202: python3 gpu/kthumb.py BASE OUT.jpg [zoom x0 y0]   (BASE from kshoot.py test)
import sys, os; sys.path[:0] = ['gpu', 'blender']; import cv2, numpy as np, kfire, kfilm as F, bpost; from PIL import Image, ImageDraw, ImageFont, ImageFilter
b, out = sys.argv[1:3]; z, x0, y0 = map(float, sys.argv[3:6]) if len(sys.argv) > 3 else (1, 0, 0); W, H = 1080, 1920
e, f = open(b + '.txt').read().split(); a = cv2.resize(cv2.imread(b + '.jpg')[..., ::-1], (W, H), interpolation=cv2.INTER_LANCZOS4); a = kfire.fire(a, np.load(b + '.npz'), F.firefile(e, float(f)))
a = a[int(y0 * H):int((y0 + 1 / z) * H), int(x0 * W):int((x0 + 1 / z) * W)]; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4).astype('f4') / 255
g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.3, 0, 1); a = np.clip(a * 1.08 + .25 * (a - .45) * (1 - np.abs(2 * a - 1)) * 2, 0, 1); a = np.clip(a + .5 * (a - cv2.GaussianBlur(a, (0, 0), 2)), 0, 1)
im = Image.fromarray((a * 255).astype('u1')).convert('RGBA')
def T(y, s, size, c):
    F_ = ImageFont.truetype(bpost.FB, size); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((W // 2, y), s, font=F_, fill=c, anchor='mt', stroke_width=size // 13, stroke_fill='#14121a')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .7))); im.alpha_composite(sh); im.alpha_composite(l)
T(110, 'FULL', 330, '#ffffff'); T(385, 'TANKS', 270, '#ffd23c'); im.convert('RGB').save(out, quality=92)
