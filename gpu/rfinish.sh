#!/bin/bash
# #197 from frames (out/rc/f) to MP4: bash gpu/rfinish.sh
cd /home/user/what-if-shorts; [ $(ls out/rc/ft/*.jpg | wc -l) = $(python3 gpu/rfilm.py | head -1 | cut -d' ' -f1) ] || { echo frames missing; exit 1; }
rm -f out/rc/p??.mp4; seq 0 11 | xargs -P4 -I{} python3 gpu/rpost.py part {} 12 && python3 gpu/rpost.py sound && ls $PWD/out/rc/p??.mp4 | sed "s|.*|file '&'|" > out/rc/list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i out/rc/list.txt -i out/rc/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/197-roller-coaster.mp4 && echo done
