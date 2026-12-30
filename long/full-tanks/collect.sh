#!/bin/bash
# Main machine: brings the helpers' pictures (and their distance pictures) in every 40 s until all are there.
cd /home/user/what-if-shorts; U=$(git remote get-url origin); F=out/jj/kf; T=$(python3 gpu/kfilm.py | tail -1 | cut -d' ' -f1)
while :; do
  for n in 1 2 3 4 5 6 7 8 9; do D=/home/user/kf-$n
    if [ -d $D/.git ]; then timeout 100 git -C $D pull -q --ff-only 2>/dev/null; else timeout 300 git clone -q --single-branch -b claude/kk-frames-$n $U $D 2>/dev/null; fi
    k=0; for j in $D/?????.jpg; do [ -f "$j" ] || continue; b=$(basename $j .jpg); [ -f $F/$b.jpg ] && continue; cp $D/$b.npz $F/$b.npz && cp $j $F/c$b.tmp && mv $F/c$b.tmp $F/$b.jpg; k=$((k+1)); done; echo "$(date +%H:%M) $n +$k total $(ls $D/?????.jpg 2>/dev/null | wc -l) of $(tail -1 long/full-tanks/share_$n.txt | tr ',' '\n' | wc -l)"
  done; c=$(ls $F/?????.jpg | wc -l); echo "$(date +%H:%M) ALL $c of $T"; [ $c -ge $T ] && break; sleep 40
done; touch $F.ALL
