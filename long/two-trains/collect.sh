#!/bin/bash
# main machine: brings the helpers' frames of one job in.   bash long/two-trains/collect.sh JOB [once]
cd /home/user/what-if-shorts; U=$(git remote get-url origin); mkdir -p out/tt/$1
while :; do for n in 1 2 3 4 5 6 7 8 9; do D=/home/user/tf-$n
  if [ -d $D/.git ]; then timeout 100 git -C $D pull -q --ff-only 2>/dev/null; else timeout 300 git clone -q --single-branch -b claude/tt-frames-$n $U $D 2>/dev/null; fi; [ -d $D/$1 ] && { cp -ln $D/$1/?????.jpg out/tt/$1/ 2>/dev/null; echo -n "$n:$(ls $D/$1 | wc -l) "; }; done; echo "$(date +%H:%M) ALL $(ls out/tt/$1/?????.jpg 2>/dev/null | wc -l)"; [ -n "${2:-}" ] && break; sleep 40; done
