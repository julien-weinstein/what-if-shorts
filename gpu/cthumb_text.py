# lettering and colour of the new thumbnail of #13: python3 gpu/cthumb_text.py PICTURE OUT.jpg BIG1 BIG2
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont, ImageFilter
f, out, t1, t2 = sys.argv[1:5]; a = cv2.resize(cv2.imread(f), (1920, 1080), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype('f4') / 255
m = cv2.GaussianBlur(a.max(2), (0, 0), 30)[..., None]; a = np.clip(a * (1 + .75 * np.clip(.55 - m, 0, 1)) * 1.10, 0, 1)      # lift the wreckage out of its own shadow
g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.4, 0, 1); a = np.clip(a + .25 * (a - .45) * (1 - np.abs(2 * a - 1)) * 2, 0, 1); a = np.clip(a + .5 * (a - cv2.GaussianBlur(a, (0, 0), 2.2)), 0, 1); im = Image.fromarray((a * 255).astype('u1')).convert('RGBA'); y = 45
for s, c in ((t1, '#ffffff'), (t2, '#ffd23c')):
    z = 330
    while ImageDraw.Draw(im).textlength(s, font=ImageFont.truetype(bpost.FB, z)) > 800: z -= 4
    l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((1880, y), s, font=ImageFont.truetype(bpost.FB, z), fill=c, anchor='rt', stroke_width=z // 12, stroke_fill='#14121a'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * .6)); im.alpha_composite(sh); im.alpha_composite(l); y += int(z * .93)
im.convert('RGB').save(out, quality=92)
