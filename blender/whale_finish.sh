#!/bin/bash
# #194 from frames to MP4 (resumable): bash blender/whale_finish.sh
cd /home/user/what-if-shorts; rm -f out/wh/f/*.lock out/wh/f/*.tmp.jpg; mkdir -p out/wh/f
for w in 1 2 3 4; do OUT=out/wh/f TH=1 /home/user/blender-env/bin/python blender/whale.py all 60 8 >> out/wh/r$w.log 2>&1 & done; wait
[ $(ls out/wh/f/*.jpg | wc -l) = $(python3 blender/whale_film.py | head -1 | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/wh/p??.mp4; seq 0 15 | xargs -P4 -I{} python3 blender/whale_post.py part {} 16 && python3 blender/whale_post.py sound && ls out/wh/p??.mp4 | sed "s|.*/|file '|;s|$|'|" > out/wh/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/wh/list.txt -i out/wh/mix.wav -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/194-whale-slide.mp4 && echo done
