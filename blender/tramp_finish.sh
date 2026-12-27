#!/bin/bash
# #193 from frames to MP4 (resumable): bash blender/tramp_finish.sh
cd /home/user/what-if-shorts; rm -f out/tr/f/*.lock out/tr/f/*.tmp.jpg; mkdir -p out/tr/f
for w in 1 2 3 4; do OUT=out/tr/f TH=1 /home/user/blender-env/bin/python blender/tramp.py all 60 12 >> out/tr/r$w.log 2>&1 & done; wait
[ $(ls out/tr/f/*.jpg | wc -l) = $(python3 blender/tramp_film.py | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/tr/p??.mp4; seq 0 15 | xargs -P4 -I{} python3 blender/tramp_post.py part {} 16 && python3 blender/tramp_post.py sound && ls out/tr/p??.mp4 | sed "s|.*/|file '|;s|$|'|" > out/tr/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/tr/list.txt -i out/tr/mix.wav -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/193-trampoline.mp4 && echo done
