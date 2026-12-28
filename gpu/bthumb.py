# 16:9 thumbnail of long-form #9: python3 gpu/bthumb.py PICTURE OUT.png "TEXT" [zoom x0 y0]
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont
f, out, txt = sys.argv[1:4]; z, x0, y0 = map(float, sys.argv[4:7]) if len(sys.argv) > 4 else (1, 0, 0)
a = cv2.imread(f); h, w = a.shape[:2]; a = a[int(y0 * h):int((y0 + 1 / z) * h), int(x0 * w):int((x0 + 1 / z) * w)]
a = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype(np.float32) / 255
g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.45, 0, 1); a = np.clip(a + .22 * (a - .5) * (1 - np.abs(2 * a - 1)) * 2, 0, 1)
im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im); s = 330
while (F := ImageFont.truetype(bpost.FB, s)).getlength(txt) > 1780: s -= 4
d.text((960, 50), txt, font=F, fill='#ffd23c', anchor='mt', stroke_width=20, stroke_fill='#1c1a22'); im.save(out)
