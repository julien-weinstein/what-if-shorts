#!/bin/bash
# Main machine: brings the helpers' frames in every 2 minutes, so the local render skips them.
cd /home/user/what-if-shorts; U=$(git remote get-url origin); F=out/tn/f
while [ ! -f out/tn/DONE ]; do
  for n in a b c; do D=/home/user/tf-$n
    if [ -d $D/.git ]; then git -C $D pull -q --ff-only 2>/dev/null; else git clone -q --single-branch -b claude/train-frames-$n $U $D 2>/dev/null; fi
    k=0; for j in $D/?????.jpg; do [ -f "$j" ] || continue; b=$(basename $j .jpg); [ -f $F/$b.jpg ] && continue; [ -f $D/$b.npz ] && cp $D/$b.npz $F/c$b.tmp && mv $F/c$b.tmp $F/$b.npz; cp $j $F/c$b.tmp && mv $F/c$b.tmp $F/$b.jpg; k=$((k+1)); done
    echo "$(date +%H:%M) $n +$k total $(ls $D/?????.jpg 2>/dev/null | wc -l)"
  done; sleep 120
done
