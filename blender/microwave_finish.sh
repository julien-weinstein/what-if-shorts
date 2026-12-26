#!/bin/bash
# after microwave.sh: fire, captions, sound -> videos/190-microwave.mp4
cd /home/user/what-if-shorts; rm -f out/mw/p?.mp4; for k in 0 1 2 3; do OMP_NUM_THREADS=1 python3 blender/microwave_post.py part $k 4 & done; python3 blender/microwave_post.py sound; wait
printf "file 'p%d.mp4'\n" 0 1 2 3 > out/mw/list.txt
ffmpeg -y -loglevel error -f concat -i out/mw/list.txt -i out/mw/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/190-microwave.mp4 && ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of csv=p=0 videos/190-microwave.mp4; ffmpeg -i videos/190-microwave.mp4 -af astats -f null - 2>&1 | grep "Peak level" | tail -1
