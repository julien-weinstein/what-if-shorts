# Lettering over the thumbnail picture (thumbfilm.py) -> out/thumbs/runaway-train.png
import sys, os, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
im = Image.open('out/tn/th3/00000.jpg').convert('RGB').resize((1280, 720), Image.LANCZOS); a = np.asarray(im) / 255.; a = np.clip(a * 1.12, 0, 1) ** .74; im = ImageEnhance.Color(Image.fromarray((a * 255).astype('u1'))).enhance(1.15); d = ImageDraw.Draw(im)
def t(s, x, y, z, col, an='ls'): d.text((x, y), s, font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', z), fill=col, anchor=an, stroke_width=z // 12, stroke_fill='#14121a')
t('NO BRAKES', 1250, 688, 158, '#ffd640', 'rs')
os.makedirs('out/thumbs', exist_ok=True); im.save('out/thumbs/runaway-train.png'); c = Image.new('RGB', (1280, 830), 'white'); c.paste(im, (0, 0)); c.paste(im.resize((180, 101), Image.LANCZOS), (20, 725)); c.save('out/tn/look.jpg')
