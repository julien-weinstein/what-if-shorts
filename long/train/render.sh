#!/bin/bash
# Full render, safe to stop and start again.   setsid nohup bash long/train/render.sh &   -> out/tn/f, then out/tn/silent.mp4, out/tn/DONE
cd /home/user/what-if-shorts; export OUT=out/tn/f; mkdir -p out/tn/f; rm -f out/tn/f/*.lock out/tn/f/*.tmp.jpg out/tn/DONE
for w in 1 2 3 4; do (for t in 1 2 3 4; do TH=1 /home/user/blender-env/bin/python long/train/shoot.py all ${PCT:-50} ${SPP:-3} >> out/tn/r$w.log 2>&1 && break; done) & done; wait
python3 long/train/finish.py all > out/tn/finish.log 2>&1 && touch out/tn/DONE
