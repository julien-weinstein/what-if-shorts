#!/bin/bash
# usage: long/stills.sh long/NAME [frac] -> renders one still per scene (at frac of its length) + contact sheet out/preview/long-sheet.png
D=$1; F=${2:-0.6}; cd /home/user/what-if-shorts
TS=$(python3 -c "import json;T=json.load(open('$D/timeline.json'));print(','.join(f\"{s['start']+s['dur']*$F:.2f}\" for s in T['scenes']))")
rm -f out/preview/lg-*.png; node engine/render.js $D/video.js out/preview/lg --stills $TS 2>&1 | grep -v "^\s*at " | tail -5
python3 -c "
from PIL import Image;import glob,re
fs=sorted(glob.glob('out/preview/lg-*.png'),key=lambda f:float(re.findall(r'lg-([\d.]+)s',f)[0]))
c=6; rows=(len(fs)+c-1)//c; im=Image.new('RGB',(384*c,216*rows))
for i,f in enumerate(fs): im.paste(Image.open(f).resize((384,216)),(384*(i%c),216*(i//c)))
im.save('out/preview/long-sheet.png'); print(len(fs),'stills')"
