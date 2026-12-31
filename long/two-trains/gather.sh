#!/bin/bash
# main machine: brings every job's frames into out/tt/full
cd /home/user/what-if-shorts; U=$(git remote get-url origin); mkdir -p out/tt/full
while :; do for n in 1 2 3 4 5 6 7 8 9; do D=/home/user/tf-$n; if [ -d $D/.git ]; then timeout 100 git -C $D pull -q --ff-only 2>/dev/null; else timeout 300 git clone -q --single-branch -b claude/tt-frames-$n $U $D 2>/dev/null; fi; echo -n "$n:"; for j in full air trn xtra xtr2 p1 p2 p3 p4 p5 p6 p6; do [ -d $D/$j ] && { cp -ln $D/$j/?????.jpg out/tt/full/ 2>/dev/null; echo -n "$j $(ls $D/$j | wc -l) "; }; done; done; echo "$(date +%H:%M) ALL $(ls out/tt/full/?????.jpg | wc -l)"; [ -n "${1:-}" ] && break; sleep 40; done
