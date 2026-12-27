#!/bin/bash
# #191 from frames to MP4 (resumable): bash blender/balloon_finish.sh
cd /home/user/what-if-shorts; rm -f out/wb/f/*.lock out/wb/f/*.tmp.jpg; mkdir -p out/wb/f
for w in 1 2 3 4; do OUT=out/wb/f TH=1 /home/user/blender-env/bin/python blender/balloon.py all 60 8 >> out/wb/r$w.log 2>&1 & done; wait
[ $(ls out/wb/f/*.jpg | wc -l) = $(python3 blender/balloon_film.py | head -1 | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/wb/p??.mp4; seq 0 15 | xargs -P4 -I{} python3 blender/balloon_post.py part {} 16 && python3 blender/balloon_post.py sound && ls out/wb/p??.mp4 | sed "s|.*/|file '|;s|$|'|" > out/wb/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/wb/list.txt -i out/wb/mix.wav -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/191-water-balloon.mp4 && echo done
