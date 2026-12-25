"""Thumbnail text over out/a67/thumb.png (made by saturn.py) -> out/thumbs/asteroid-1967.png"""
import sys, cv2, numpy as np; sys.path.insert(0, 'cine')
from PIL import Image, ImageDraw, ImageFont
im = Image.open('out/a67/thumb.png').convert('RGB').resize((1280, 720), Image.LANCZOS); a = np.asarray(im).astype('f4') / 255; g = cv2.GaussianBlur(np.maximum(a - .72, 0), (0, 0), 22); a = np.clip(a + g * 1.1, 0, 1); a = np.clip((a - .5) * 1.10 + .5, 0, 1); im = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(im)
def t(s, x, y, size, col): d.text((x, y), s, font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', size), fill=col, stroke_width=size // 13, stroke_fill='#14121a')
t('WITH 1967 TECH', 44, 446, 74, '#ffffff'); t('STOP THIS', 38, 520, 168, '#ffd23c'); im.save('out/thumbs/asteroid-1967.png')
s = im.resize((180, 101), Image.LANCZOS); c = Image.new('RGB', (1280, 830), 'white'); c.paste(im, (0, 0)); c.paste(s, (20, 725)); c.save('out/a67/t2.jpg')
