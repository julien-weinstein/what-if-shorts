#!/bin/bash
# #196 from frames (out/co/f) to MP4: bash gpu/cfinish.sh
cd /home/user/what-if-shorts; [ $(ls out/co/f/*.jpg | wc -l) = $(python3 gpu/cfilm.py | head -1 | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/co/p??.mp4; seq 0 11 | xargs -P4 -I{} python3 gpu/cpost.py part {} 12 && python3 gpu/cpost.py sound && ls $PWD/out/co/p??.mp4 | sed "s|.*|file '&'|" > out/co/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/co/list.txt -i out/co/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/196-coke-mentos.mp4 && echo done
