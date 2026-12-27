#!/bin/bash
# #192 from frames to MP4 (resumable): bash blender/washer_finish.sh
cd /home/user/what-if-shorts; rm -f out/wm/f/*.lock out/wm/f/*.tmp.jpg; mkdir -p out/wm/f
for w in 1 2 3 4; do OUT=out/wm/f TH=1 /home/user/blender-env/bin/python blender/washer.py all 60 7 >> out/wm/r$w.log 2>&1 & done; wait
[ $(ls out/wm/f/*.jpg | wc -l) = $(python3 blender/washer_film.py | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/wm/p??.mp4; seq 0 15 | xargs -P4 -I{} python3 blender/washer_post.py part {} 16 && python3 blender/washer_post.py sound && ls out/wm/p??.mp4 | sed "s|.*/|file '|;s|$|'|" > out/wm/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/wm/list.txt -i out/wm/mix.wav -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/192-washing-machine.mp4 && bash blender/washer_trim.sh && echo done
