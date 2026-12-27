#!/bin/bash
if [ "$1" = wait ]; then while pgrep -f "queue3.sh$" > /dev/null; do sleep 5; done; fi
# finish #191, then #192, then #193, using the whole machine for each (safe to start again)
cd /home/user/what-if-shorts; while pgrep -f blender/balloon_all.sh > /dev/null; do sleep 10; done
D() { [ -e out/$1/SENT ] || { bash blender/$2_finish.sh > out/$1/finish.log 2>&1; grep -q ^done out/$1/finish.log && touch out/$1/SENT; }; }
D wb balloon; D wm washer; D tr tramp; tail -n1 out/w[bm]/finish.log out/tr/finish.log
