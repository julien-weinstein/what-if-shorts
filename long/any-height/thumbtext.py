import cv2, numpy as np; from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', s)
def make(src, out, items, at=(.38, .36)):
    im = cv2.imread(src); g = im.astype('f4').mean(2, keepdims=True); im = np.clip((g + (im - g) * 1.28 - 128) * 1.10 + 126, 0, 255); h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w]; im *= (1 - .32 * np.clip(np.hypot(x / w - .5, y / h - .5) * 1.7 - .45, 0, 1))[..., None]; sp = np.clip(1.25 - np.hypot((x / w - at[0]) / .20, (y / h - at[1]) / .34), 0, 1)[..., None]; g = im.mean(2, keepdims=True); im = im * sp + ((g + (im - g) * .75) * .60) * (1 - sp); im = Image.fromarray(im.astype('u1')[..., ::-1]).resize((1920, 1080), Image.LANCZOS); d = ImageDraw.Draw(im)
    for t, xy, s, c, a in items: d.text((xy[0] + 6, xy[1] + 10), t, font=F(s), fill=(0, 0, 0), anchor=a, stroke_width=int(s * .085), stroke_fill=(0, 0, 0)); d.text(xy, t, font=F(s), fill=c, anchor=a, stroke_width=int(s * .075), stroke_fill=(12, 16, 26))
    im.resize((1280, 720), Image.LANCZOS).save(out, quality=94); return im
import os; os.makedirs('videos/long', exist_ok=True); os.makedirs('out/thumbs', exist_ok=True); Y, W = (255, 214, 50), (255, 255, 255)
A = make('out/jth/a.jpg', 'out/thumbs/L6-A.jpg', [('300 m UP', (1870, 120), 150, W, 'rm'), ('NOW LAND', (960, 905), 330, Y, 'mm')])
B = make('out/jth/b.jpg', 'out/thumbs/L6-B.jpg', [('HOW DO I', (70, 190), 215, W, 'lm'), ('LAND?', (1850, 938), 290, Y, 'rm')], (.41, .50))
s = Image.new('RGB', (1600, 560)); [s.paste(i.resize((800, 450)), (k * 800, 0)) for k, i in enumerate((A, B))]; [s.paste(i.resize((180, 101)), (k * 800, 455)) for k, i in enumerate((A, B))]; s.save('out/thumbs/L6.jpg')
