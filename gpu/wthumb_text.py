# lettering of the wind thumbnail: python3 gpu/wthumb_text.py PICTURE OUT.png STYLE [zoom x0 y0]
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont, ImageFilter
f, out, st = sys.argv[1:4]; z, x0, y0 = map(float, sys.argv[4:7]) if len(sys.argv) > 4 else (1, 0, 0)
a = cv2.imread(f); h, w = a.shape[:2]; a = a[int(y0 * h):int((y0 + 1 / z) * h), int(x0 * w):int((x0 + 1 / z) * w)]; a = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype('f4') / 255
a = np.clip(a * 1.18, 0, 1); g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.5, 0, 1); a = np.clip(a + .3 * (a - .45) * (1 - np.abs(2 * a - 1)) * 2, 0, 1); b = cv2.GaussianBlur(a, (0, 0), 2.2); a = np.clip(a + .6 * (a - b), 0, 1)
im = Image.fromarray((a * 255).astype('u1')).convert('RGBA'); F = lambda s: ImageFont.truetype(bpost.FB, s)
def T(x, y, s, z, c, an='lt', rot=0):
    l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((x, y), s, font=F(z), fill=c, anchor=an, stroke_width=z // 13, stroke_fill='#14121a'); l = l.rotate(rot, center=(x, y), resample=Image.BICUBIC) if rot else l
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * .6)); im.alpha_composite(sh); im.alpha_composite(l)
if st == 'num': T(60, 50, '400', 400, '#ffd23c'); T(75, 425, 'KM/H', 190, '#ffffff')
if st == 'numr': T(1860, 50, '400', 400, '#ffd23c', 'rt'); T(1850, 425, 'KM/H', 190, '#ffffff', 'rt')
if st == 'x2': T(60, 50, 'WIND', 250, '#ffffff'); T(60, 290, '×2 ×2 ×2', 250, '#ffd23c')
if st == 'f5': T(1870, 60, 'NOT', 230, '#ffffff', 'rt'); T(1870, 290, 'AN F5', 270, '#ffd23c', 'rt')
if st == 'f12': T(1870, 40, 'F12', 430, '#ffd23c', 'rt')
if st == 'ohio': T(60, 45, 'OHIO', 300, '#ffd23c'); T(66, 345, 'IS GONE', 168, '#ffffff')
im.convert('RGB').save(out, quality=92)
if st == 'light': T(1885, 60, '99.99%', 262, '#ffd23c', 'rt'); T(1885, 330, 'LIGHT SPEED', 138, '#ffffff', 'rt'); im.convert('RGB').save(out, quality=92)
if st == 'never': T(60, 50, 'NEVER', 300, '#ffd23c'); T(66, 350, 'STOPS', 300, '#ffffff'); im.convert('RGB').save(out, quality=92)
if st == 'neverr': T(1870, 50, 'NEVER', 300, '#ffd23c', 'rt'); T(1870, 350, 'STOPS', 300, '#ffffff', 'rt'); im.convert('RGB').save(out, quality=92)
if st == 'tsar': T(60, 45, 'TSAR', 300, '#ffd23c'); T(60, 325, 'BOMBA', 300, '#ffd23c'); T(66, 622, 'NEVER STOPS', 146, '#ffffff'); im.convert('RGB').save(out, quality=92)
if st == 'proton': T(55, 20, '+1', 390, '#ffd23c'); T(62, 398, 'PROTON', 185, '#ffffff'); im.convert('RGB').save(out, quality=92)
if st == 'glass': T(700, 800, '+1', 205, '#ffd23c'); T(960, 800, 'PROTON', 205, '#ffffff'); im.convert('RGB').save(out, quality=93)
if st == 'loud': T(960, 30, 'LED ZEPPELIN', 216, '#ffffff', 'mt'); T(960, 250, 'AT 300 DECIBELS', 128, '#ffd23c', 'mt'); im.convert('RGB').save(out, quality=93)
if st == 'atom': T(600, 822, '+1', 232, '#ffd23c'); T(895, 822, 'PROTON', 232, '#ffffff'); im.convert('RGB').save(out, quality=93)
if st == 'heavy': T(1880, 690, '16 TRILLION', 205, '#ffd23c', 'rt'); T(1880, 885, 'TONS', 190, '#ffffff', 'rt'); im.convert('RGB').save(out, quality=93)
if st == 'heavy2': T(960, 22, '100 BILLION TONS', 205, '#ffd23c', 'mt'); im.convert('RGB').save(out, quality=93)
if st == 'saber': T(70, 18, '×2', 205, '#5cff80'); T(372, 18, 'EVERY SWING', 205, '#ffffff'); im.convert('RGB').save(out, quality=93)
