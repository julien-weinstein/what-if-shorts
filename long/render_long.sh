#!/bin/bash
# usage: long/render_long.sh NAME   (renders long/NAME/video.js -> videos/NAME.mp4, log in out/NAME.log)
N=$1; cd /home/user/what-if-shorts; L=out/$N.log; : > $L
{ date; python3 long/build.py long/$N && node engine/render.js long/$N/video.js out/$N && python3 long/audio_long.py long/$N out/$N \
  && ffmpeg -y -loglevel error -i out/$N.mp4 -c:v libx264 -crf 20 -preset slow -c:a copy -movflags +faststart videos/$N.mp4 \
  && ffprobe -v error -show_entries format=duration -of csv=p=0 videos/$N.mp4 && ffmpeg -i videos/$N.mp4 -af astats -f null - 2>&1 | grep "Peak level" | tail -1; date; echo DONE; } >> $L 2>&1
