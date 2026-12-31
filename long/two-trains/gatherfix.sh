#!/bin/bash
# main machine: collects redrawn frames in out/tt/fix; copy them over out/tt/full when complete
cd /home/user/what-if-shorts; mkdir -p out/tt/fix
while :; do for n in 1 2 3 4 5 6 7 8 9; do D=/home/user/tf-$n; timeout 100 git -C $D pull -q --ff-only 2>/dev/null; [ -d $D/fix2 ] && cp -n $D/fix2/?????.jpg out/tt/fix/; [ -d $D/fix ] && { cp -n $D/fix/?????.jpg out/tt/fix/; echo -n "$n:$(ls $D/fix | wc -l) "; }; done; echo "$(date +%H:%M) FIX $(ls out/tt/fix/?????.jpg | wc -l)"; sleep 40; done
