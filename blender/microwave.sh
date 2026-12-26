#!/bin/bash
# Full render of the microwave short: 4 resumable workers, then out/mw/DONE.   setsid nohup bash blender/microwave.sh &
cd /home/user/what-if-shorts; rm -f out/mw/f/*.lock out/mw/f/*.tmp.jpg out/mw/DONE; export OUT=out/mw/f TH=1
for i in 1 2 3 4; do /home/user/blender-env/bin/python blender/microwave.py all 60 12 > out/mw/full$i.log 2>&1 & done; wait; touch out/mw/DONE
