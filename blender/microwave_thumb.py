# Thumbnail: frame rendered at 100 % into out/mw/th, brightened, big words
import cv2, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
im = cv2.imread('out/mw/th/0965.jpg').astype('f4') / 255; L = im ** 2.2 * 1.7; L += cv2.GaussianBlur(np.clip(L - .45, 0, 1), (0, 0), 40) * .8; im = Image.fromarray((np.clip(L, 0, 1) ** (1 / 2.2) * 255).astype('u1')[..., ::-1])
z = 960; x0, y0 = 105, 215; im = ImageEnhance.Color(im.crop((x0, y0, x0 + z, y0 + z * 16 // 9)).resize((1080, 1920), Image.LANCZOS)).enhance(1.2); d = ImageDraw.Draw(im)
def line(s, y, c, size):
    while (F := ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', size)).getlength(s) > 980: size -= 4
    d.text((540, y), s, font=F, fill=c, anchor='mt', stroke_width=size // 13, stroke_fill='#1c1a22')
line('6 MINUTES', 1290, '#ffffff', 220); line('ON HIGH', 1480, '#ffd23c', 300); im.save('out/thumbs/190-microwave.png')
