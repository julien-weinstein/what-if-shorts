"""Text over out/dc/thumb.png (from thumb_scene.py) -> out/thumbs/double-crash.png"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
im = ImageEnhance.Color(Image.open('out/dc/thumb.png').convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(1.12); d = ImageDraw.Draw(im)
def t(s, x, y, size, col): d.text((x, y), s, font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', size), fill=col, stroke_width=size // 13, stroke_fill='#14121a')
t('839 MILLION', 40, 26, 176, '#ffd23c'); t('KM/H', 46, 196, 120, '#ffffff'); im.save('out/thumbs/double-crash.png')
if len(sys.argv) > 1: c = Image.new('RGB', (1280, 830), 'white'); c.paste(im, (0, 0)); c.paste(im.resize((180, 101), Image.LANCZOS), (20, 725)); c.save(sys.argv[1])
