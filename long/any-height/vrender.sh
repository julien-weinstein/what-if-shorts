#!/bin/bash
# Vertical Shorts render, resumable: 4 workers share the frames through .lock files
cd /home/user/what-if-shorts; export OUT=out/jv TH=1; mkdir -p $OUT; rm -f $OUT/*.lock $OUT/*.tmp.jpg $OUT/DONE
for i in 1 2 3 4; do (for k in 1 2 3; do /home/user/blender-env/bin/python long/any-height/vshoot.py all 60 2 >> $OUT/w$i.log 2>&1; done) & sleep 2; done; wait; echo done > $OUT/DONE
