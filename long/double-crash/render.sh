#!/bin/bash
# Full render, safe to stop and start again.   setsid nohup bash long/double-crash/render.sh &
cd /home/user/what-if-shorts; export OUT=out/dc/f; mkdir -p $OUT; rm -f $OUT/*.lock $OUT/*.tmp.jpg out/dc/DONE
for w in 1 2 3 4; do (for t in 1 2 3; do TH=1 /home/user/blender-env/bin/python long/double-crash/dblender.py all ${PCT:-55} ${SPP:-3} >> out/dc/b$w.log 2>&1 && break; done; for t in 1 2 3; do SC=.8 python3 long/double-crash/space.py all >> out/dc/c$w.log 2>&1 && break; done) & done; wait
SC=.8 python3 long/double-crash/space.py all recap >> out/dc/c1.log 2>&1; ls $OUT/*.jpg | wc -l > out/dc/DONE
