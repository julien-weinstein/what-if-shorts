#!/bin/bash
# #195 from frames (out/sh/f) to MP4: bash gpu/sh_finish.sh
cd /home/user/what-if-shorts; [ $(ls out/sh/f/*.jpg | wc -l) = $(python3 gpu/shfilm.py | head -1 | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/sh/p??.mp4; seq 0 11 | xargs -P4 -I{} python3 gpu/sh_post.py part {} 12 && python3 gpu/sh_post.py sound && ls $PWD/out/sh/p??.mp4 | sed "s|.*|file '&'|" > out/sh/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/sh/list.txt -i out/sh/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/195-shredder.mp4 && echo done
